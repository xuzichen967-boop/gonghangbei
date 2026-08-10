# 绿链融通 AI 预测模块

提供基于 LSTM 的资金需求预测能力，为贷款额度、周转需求和风险判断提供辅助参考。

## 环境要求

- Python 3.10+
- pip

## 安装与运行

在本目录执行：

pip install -r requirements.txt
python lstm_predictor.py
python predict_api.py

其中 lstm_predictor.py 用于训练或生成预测模型，predict_api.py 启动 Flask 预测接口。

## 文件说明

- lstm_predictor.py：LSTM 预测逻辑
- predict_api.py：Flask API 服务
- requirements.txt：Python 依赖
