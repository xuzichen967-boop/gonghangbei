# 绿链融通 AI 模块 —— LSTM 资金需求预测

## 功能说明

基于农户历史数据（销售额、种植面积、温度、降雨量、价格指数等10维特征），使用双层LSTM模型预测未来30天的资金缺口，供银行端提前授信参考。

## 文件结构

```
greenchain-ai/
├── lstm_predictor.py   # 模型定义 + 训练脚本（可独立运行）
├── predict_api.py       # Flask 预测服务（供后端调用）
├── requirements.txt     # Python 依赖
└── README.md           # 本文件
```

## 快速开始

### 1. 安装依赖

```bash
cd greenchain-ai
pip install -r requirements.txt
```

### 2. 训练模型

```bash
python lstm_predictor.py
```

输出示例：
```
============================================================
  🌿 绿链融通 LSTM 资金需求预测模型
============================================================

  💻 设备: cuda (或 cpu)

📁 生成模拟数据...
   样本数: 3000, 特征数: 10
🔧 构建滑动窗口数据集...
   训练集: 2400, 测试集: 600

🧠 模型参数量: 42,xxx

🚀 开始训练...

  Epoch [ 1/80]  Train Loss: 0.08234  Val Loss: 0.06512  LR: 0.001000
  Epoch [20/80]  Train Loss: 0.01245  Val Loss: 0.01567  LR: 0.001000
  Epoch [40/80]  Train Loss: 0.00678  Val Loss: 0.00891  LR: 0.000500
  ...
  Epoch [80/80]  Train Loss: 0.00312  Val Loss: 0.00543  LR: 0.000250

  📊 测试结果：
     MAPE: 3.85%  (目标 <5%)
     RMSE: 1.234 万元
     样本数: 600

💾 模型已保存至 lstm_fund_gap.pth
📈 结果图已保存至 lstm_results.png
```

### 3. 启动预测服务

```bash
python predict_api.py
```

服务默认监听 `http://localhost:5000`

### 4. 调用API

**单条预测：**

```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "farmerId": 1,
    "features": [
      [50,10,28,150,110,0,5,3,2,1],
      [52,10,29,155,112,0,5,3,2,1],
      ... (共30个时间步)
    ]
  }'
```

响应：
```json
{
  "farmerId": 1,
  "predicted_gap": 12.53,
  "unit": "万元",
  "model": "LSTM-v1.0"
}
```

**批量预测：**

```bash
curl -X POST http://localhost:5000/predict/batch \
  -H "Content-Type: application/json" \
  -d '{
    "requests": [
      {"farmerId": 1, "features": [[...], ...]},
      {"farmerId": 2, "features": [[...], ...]}
    ]
  }'
```

## 特征说明

| 序号 | 特征名 | 含义 | 取值范围 |
|------|--------|------|---------|
| 1 | sales | 历史销售额（万元） | 30~100 |
| 2 | area | 种植面积（亩） | 5~20 |
| 3 | temp | 采收季平均温度（℃） | 20~38 |
| 4 | rainfall | 降雨量（mm） | 50~300 |
| 5 | price_index | 市场批发价格指数 | 80~130 |
| 6 | holiday | 是否节假日 | 0/1 |
| 7 | labor_cost | 人工成本（万元） | 2~8 |
| 8 | fuel_cost | 燃油/运输成本（万元） | 1~5 |
| 9 | storage_cost | 仓储成本（万元） | 0.5~3 |
| 10 | green_cert | 绿色认证 | 0/1 |

## 性能预期

| 指标 | 预期值 |
|------|--------|
| MAPE（平均绝对百分比误差） | < 5% |
| RMSE（均方根误差） | < 2 万元 |
| 单条预测耗时（CPU） | < 50ms |
| 单条预测耗时（GPU） | < 10ms |

## 与后端集成

Spring Boot 后端通过 HTTP 调用本服务：

```java
@Value("${lstm.url}")
private String lstmUrl;  // http://localhost:5000/predict

public double predictFundGap(Long farmerId, List<List<Double>> features) {
    Map<String, Object> body = Map.of(
        "farmerId", farmerId,
        "features", features
    );
    ResponseEntity<Map> resp = restTemplate.postForEntity(lstmUrl, body, Map.class);
    return Double.parseDouble(resp.getBody().get("predicted_gap").toString());
}
```

## 注意事项

1. **模拟数据**：当前使用合成数据训练，正式部署时需替换为真实农户数据
2. **模型更新**：建议每季度用新数据微调模型
3. **特征工程**：实际部署时可加入更多特征（如天气预警、市场供需比等）
4. **GPU加速**：训练时使用GPU可加速5-10倍，推理时CPU即可满足需求
