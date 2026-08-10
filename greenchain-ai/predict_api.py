"""
LSTM 预测服务 —— Flask API
====================================
提供 /predict 和 /predict/batch 接口，
供 Spring Boot 后端和微信小程序调用。

启动：python predict_api.py
默认端口：5000

依赖：pip install flask torch pandas numpy scikit-learn
"""

import json
import numpy as np
import torch
from flask import Flask, request, jsonify
from lstm_predictor import LSTMPredictor  # 复用训练脚本中的模型定义

app = Flask(__name__)

# ==================== 全局变量 ====================
MODEL = None
SCALER = None
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
FEATURE_DIM = 10   # 与训练脚本一致
LOOKBACK = 30

# ==================== 模型加载 ====================
def load_model(model_path='lstm_fund_gap.pth'):
    """加载训练好的模型权重"""
    global MODEL
    MODEL = LSTMPredictor(input_dim=FEATURE_DIM, hidden_dim=64)
    MODEL.load_state_dict(torch.load(model_path, map_location=DEVICE))
    MODEL.to(DEVICE)
    MODEL.eval()
    print(f'  ✅ 模型已加载: {model_path}')

def load_scaler(scaler_path='scaler.json'):
    """加载归一化器参数"""
    global SCALER
    try:
        with open(scaler_path, 'r') as f:
            params = json.load(f)
        from sklearn.preprocessing import MinMaxScaler
        SCALER = MinMaxScaler()
        SCALER.min_ = np.array(params['min'])
        SCALER.scale_ = np.array(params['scale'])
        SCALER.n_features_in_ = len(params['min'])
        print(f'  ✅ Scaler已加载: {scaler_path}')
    except FileNotFoundError:
        print(f'  ⚠️ Scaler文件不存在，使用归一化假设（仅Demo）')
        SCALER = None

# ==================== 辅助函数 ====================
def preprocess(features_list):
    """
    将输入特征列表转换为模型输入张量
    features_list: list of list, shape (1, LOOKBACK, FEATURE_DIM) 或 (N, LOOKBACK, FEATURE_DIM)
    """
    arr = np.array(features_list, dtype=np.float32)
    if SCALER is not None:
        # 对最后一列（fund_gap位置）填充0，做完整归一化
        pad = np.zeros((arr.shape[0], arr.shape[1], 1))
        arr_padded = np.concatenate([arr, pad], axis=2)
        arr_scaled = SCALER.transform(arr_padded.reshape(-1, SCALER.n_features_in_))
        arr = arr_scaled[:, :-1].reshape(arr.shape)
    return torch.from_numpy(arr).to(DEVICE)

def inverse_predict(y_scaled):
    """将模型输出反归一化为实际资金缺口（万元）"""
    if SCALER is None:
        return float(y_scaled)
    pad = np.zeros((len(y_scaled), SCALER.n_features_in_ - 1))
    combined = np.concatenate([pad, np.array(y_scaled).reshape(-1, 1)], axis=1)
    inv = SCALER.inverse_transform(combined)
    return inv[:, -1].tolist()

# ==================== API 路由 ====================
@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'model_loaded': MODEL is not None})

@app.route('/predict', methods=['POST'])
def predict():
    """
    单条预测接口
    请求体：{"farmerId": 1, "features": [[...30天×10维特征...]]}
    响应：{"predicted_gap": 12.5, "unit": "万元"}
    """
    if MODEL is None:
        return jsonify({'error': '模型未加载'}), 503

    data = request.json
    if 'features' not in data:
        return jsonify({'error': '缺少 features 字段'}), 400

    features = data['features']
    if len(features) != LOOKBACK:
        return jsonify({'error': f'特征序列长度应为{LOOKBACK}'}), 400
    if len(features[0]) != FEATURE_DIM:
        return jsonify({'error': f'每步特征维度应为{FEATURE_DIM}'}), 400

    tensor = preprocess([features])  # (1, 30, 10)
    with torch.no_grad():
        pred_scaled = MODEL(tensor).cpu().numpy().flatten()

    pred_value = inverse_predict(pred_scaled)[0]

    return jsonify({
        'farmerId': data.get('farmerId', -1),
        'predicted_gap': round(float(pred_value), 2),
        'unit': '万元',
        'model': 'LSTM-v1.0'
    })

@app.route('/predict/batch', methods=['POST'])
def predict_batch():
    """
    批量预测接口
    请求体：{"requests": [{"farmerId":1, "features":[...]}, ...]}
    """
    if MODEL is None:
        return jsonify({'error': '模型未加载'}), 503

    data = request.json
    results = []
    for req in data.get('requests', []):
        fid = req.get('farmerId', -1)
        features = req.get('features', [])
        if len(features) != LOOKBACK or len(features[0]) != FEATURE_DIM:
            results.append({'farmerId': fid, 'error': '特征格式错误'})
            continue
        tensor = preprocess([features])
        with torch.no_grad():
            pred = MODEL(tensor).cpu().numpy().flatten()
        val = inverse_predict(pred)[0]
        results.append({'farmerId': fid, 'predicted_gap': round(float(val), 2)})

    return jsonify({'results': results, 'count': len(results)})

# ==================== 启动 ====================
if __name__ == '__main__':
    print('='*50)
    print('  🌿 绿链融通 LSTM 预测服务 v1.0')
    print('='*50)
    load_model()
    load_scaler()
    print('\n🚀 服务启动中... http://localhost:5000\n')
    app.run(host='0.0.0.0', port=5000, debug=False)
