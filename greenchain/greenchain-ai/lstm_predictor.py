"""
LSTM 资金需求预测模型 —— 绿链融通方案核心算法
==============================================
功能：基于农户历史数据（销售额、面积、温度、降雨量、价格指数等），
      预测未来30天的资金缺口，供银行提前授信参考。

依赖：pip install torch pandas numpy scikit-learn matplotlib

作者：绿链融通开发组
版本：v1.0
"""

import pandas as pd
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # 无显示环境

# ==================== 1. 生成模拟数据 ====================
def generate_synthetic_data(num_samples=3000, seed=42):
    """
    生成模拟农户数据，10维特征：
    sales, area, temp, rainfall, price_index, holiday,
    labor_cost, fuel_cost, storage_cost, green_certified
    """
    np.random.seed(seed)
    data = {
        'sales':         np.random.uniform(30, 100, num_samples),  # 历史销售额（万元）
        'area':          np.random.uniform(5, 20, num_samples),     # 种植面积（亩）
        'temp':          np.random.uniform(20, 38, num_samples),    # 采收季平均温度（℃）
        'rainfall':      np.random.uniform(50, 300, num_samples),   # 降雨量（mm）
        'price_index':   np.random.uniform(80, 130, num_samples),  # 市场批发价格指数
        'holiday':       np.random.choice([0, 1], num_samples, p=[0.7,0.3]),  # 节假日因子
        'labor_cost':    np.random.uniform(2, 8, num_samples),     # 人工成本（万元）
        'fuel_cost':     np.random.uniform(1, 5, num_samples),     # 燃油/运输成本（万元）
        'storage_cost':  np.random.uniform(0.5, 3, num_samples),  # 仓储成本（万元）
        'green_cert':    np.random.choice([0, 1], num_samples, p=[0.4,0.6]),  # 绿色认证
    }
    df = pd.DataFrame(data)

    # 构造资金缺口（目标变量）：与面积正相关，与销售额负相关，加噪声
    df['fund_gap'] = (
        df['area'] * 2.8
        - df['sales'] * 0.25
        + df['temp'] * 0.15
        + df['rainfall'] * 0.01
        + df['labor_cost'] * 1.5
        + df['fuel_cost'] * 0.8
        + np.random.normal(0, 3, num_samples)
    )
    df['fund_gap'] = df['fund_gap'].clip(0, 30)  # 限制在0~30万
    return df

# ==================== 2. 数据预处理 ====================
def prepare_dataset(df, feature_cols, lookback=30, test_size=0.2):
    """构建滑动窗口样本"""
    scaler = MinMaxScaler()
    scaled = scaler.fit_transform(df[feature_cols + ['fund_gap']])

    X, y = [], []
    for i in range(lookback, len(scaled)):
        X.append(scaled[i-lookback:i, :-1])       # 前lookback步的特征
        y.append(scaled[i, -1])                    # 第i步的目标（fund_gap）

    X = np.array(X, dtype=np.float32)
    y = np.array(y, dtype=np.float32).reshape(-1, 1)

    # 划分训练/测试集
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=42)

    train_ds = TensorDataset(torch.from_numpy(X_train), torch.from_numpy(y_train))
    test_ds  = TensorDataset(torch.from_numpy(X_test), torch.from_numpy(y_test))

    return train_ds, test_ds, scaler

# ==================== 3. LSTM 模型定义 ====================
class LSTMPredictor(nn.Module):
    """双层LSTM + LayerNorm + Dropout + 全连接输出"""

    def __init__(self, input_dim=10, hidden_dim=64, num_layers=2, output_dim=1, dropout=0.2):
        super().__init__()
        self.lstm = nn.LSTM(
            input_size=input_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0
        )
        self.layer_norm = nn.LayerNorm(hidden_dim)
        self.dropout = nn.Dropout(dropout)
        self.fc = nn.Linear(hidden_dim, output_dim)

    def forward(self, x):
        lstm_out, _ = self.lstm(x)           # (B, T, H)
        last = lstm_out[:, -1, :]             # 取最后时间步 (B, H)
        normed = self.layer_norm(last)
        dropped = self.dropout(normed)
        output = self.fc(dropped)              # (B, 1)
        return output

# ==================== 4. 训练函数 ====================
def train_model(model, train_loader, test_loader, device, epochs=80, lr=0.001):
    criterion = nn.MSELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-5)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=10, factor=0.5)

    train_losses, val_losses = [], []

    for epoch in range(epochs):
        model.train()
        total_loss = 0
        for X_batch, y_batch in train_loader:
            X_batch, y_batch = X_batch.to(device), y_batch.to(device)
            optimizer.zero_grad()
            pred = model(X_batch)
            loss = criterion(pred, y_batch)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=5.0)
            optimizer.step()
            total_loss += loss.item()

        avg_train = total_loss / len(train_loader)
        train_losses.append(avg_train)

        # 验证
        model.eval()
        val_loss = 0
        with torch.no_grad():
            for X_v, y_v in test_loader:
                X_v, y_v = X_v.to(device), y_v.to(device)
                val_loss += criterion(model(X_v), y_v).item()
        avg_val = val_loss / len(test_loader)
        val_losses.append(avg_val)
        scheduler.step(avg_val)

        if (epoch + 1) % 20 == 0 or epoch == 0:
            lr_now = optimizer.param_groups[0]['lr']
            print(f'  Epoch [{epoch+1:3d}/{epochs}]  Train Loss: {avg_train:.5f}  Val Loss: {avg_val:.5f}  LR: {lr_now:.6f}')

    return train_losses, val_losses

# ==================== 5. 评估函数 ====================
def evaluate(model, test_loader, device, scaler):
    model.eval()
    all_pred, all_true = [], []
    with torch.no_grad():
        for X_batch, y_batch in test_loader:
            X_batch = X_batch.to(device)
            pred = model(X_batch).cpu().numpy()
            all_pred.append(pred)
            all_true.append(y_batch.numpy())

    pred = np.concatenate(all_pred)
    true = np.concatenate(all_true)

    # 反归一化（用fund_gap在scaler中的索引=最后一列）
    pred_inv = scaler.inverse_transform(
        np.concatenate([np.zeros((len(pred), scaler.n_features_in_-1)), pred], axis=1)
    )[:, -1]
    true_inv = scaler.inverse_transform(
        np.concatenate([np.zeros((len(true), scaler.n_features_in_-1)), true], axis=1)
    )[:, -1]

    mape = np.mean(np.abs((true_inv - pred_inv) / (true_inv + 1e-8))) * 100
    rmse = np.sqrt(np.mean((true_inv - pred_inv) ** 2))

    print(f'\n  📊 测试结果：')
    print(f'     MAPE: {mape:.2f}%  (目标 <5%)')
    print(f'     RMSE: {rmse:.3f} 万元')
    print(f'     样本数: {len(true_inv)}')

    return pred_inv, true_inv, mape, rmse

# ==================== 6. 绘图 ====================
def plot_results(true, pred, train_losses, val_losses, save_path='lstm_results.png'):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # 左图：预测vs真实
    axes[0].scatter(true, pred, alpha=0.5, s=20, color='#1A6B3C')
    axes[0].plot([0, 30], [0, 30], 'r--', label='完美预测线')
    axes[0].set_xlabel('真实资金缺口（万元）')
    axes[0].set_ylabel('预测资金缺口（万元）')
    axes[0].set_title('LSTM 预测 vs 真实值')
    axes[0].legend()

    # 右图：训练曲线
    axes[1].plot(train_losses, label='Train Loss')
    axes[1].plot(val_losses, label='Val Loss')
    axes[1].set_xlabel('Epoch')
    axes[1].set_ylabel('MSE Loss')
    axes[1].set_title('训练过程')
    axes[1].legend()
    axes[1].set_yscale('log')

    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f'  📈 结果图已保存至 {save_path}')

# ==================== 7. 主程序 ====================
if __name__ == '__main__':
    print('='*60)
    print('  🌿 绿链融通 LSTM 资金需求预测模型')
    print('='*60)

    # 配置
    FEATURE_COLS = ['sales', 'area', 'temp', 'rainfall', 'price_index',
                    'holiday', 'labor_cost', 'fuel_cost', 'storage_cost', 'green_cert']
    LOOKBACK = 30
    HIDDEN = 64
    BATCH = 32
    EPOCHS = 80

    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f'\n  💻 设备: {device}')

    # 1. 生成数据
    print('\n📁 生成模拟数据...')
    df = generate_synthetic_data(num_samples=3000)
    print(f'   样本数: {len(df)}, 特征数: {len(FEATURE_COLS)}')

    # 2. 构建数据集
    print('🔧 构建滑动窗口数据集...')
    train_ds, test_ds, scaler = prepare_dataset(df, FEATURE_COLS, lookback=LOOKBACK)
    train_loader = DataLoader(train_ds, batch_size=BATCH, shuffle=True)
    test_loader  = DataLoader(test_ds, batch_size=BATCH, shuffle=False)
    print(f'   训练集: {len(train_ds)}, 测试集: {len(test_ds)}')

    # 3. 创建模型
    model = LSTMPredictor(input_dim=len(FEATURE_COLS), hidden_dim=HIDDEN).to(device)
    total_params = sum(p.numel() for p in model.parameters())
    print(f'\n🧠 模型参数量: {total_params:,}')

    # 4. 训练
    print('\n🚀 开始训练...\n')
    train_losses, val_losses = train_model(model, train_loader, test_loader, device, epochs=EPOCHS)

    # 5. 评估
    pred_inv, true_inv, mape, rmse = evaluate(model, test_loader, device, scaler)

    # 6. 保存模型
    torch.save(model.state_dict(), 'lstm_fund_gap.pth')
    print(f'\n💾 模型已保存至 lstm_fund_gap.pth')

    # 7. 绘图
    plot_results(true_inv, pred_inv, train_losses, val_losses)

    # 8. 输出示例预测
    print(f'\n📋 示例预测（前5条测试样本）：')
    for i in range(min(5, len(true_inv))):
        print(f'   真实: {true_inv[i]:6.2f}万  预测: {pred_inv[i]:6.2f}万  误差: {abs(true_inv[i]-pred_inv[i]):.2f}万')

    print(f'\n✅ 全部完成！MAPE={mape:.2f}%')
