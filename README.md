# 工商银行“绿链融通”

面向地理标志生鲜水果产业的绿色供应链金融方案。项目包含微信小程序前端、Spring Boot 后端和 AI 预测模块，覆盖绿色冷链专项贷、上市季极速周转贷、冷链品质险、绿色碳积分与信用共治等场景。

## 在线演示

- 前端体验：[GreenChain Demo](https://greenchain-demo.vercel.app)
- 浏览器静态演示：greenchain-miniapp/design/full-demo.html

## 项目结构

- greenchain-miniapp/：微信小程序前端与可交互浏览器 Demo
- greenchain-backend/：Spring Boot 业务后端
- greenchain-ai/：LSTM 预测与 Flask 服务

## 本地运行

1. 在浏览器中打开 greenchain-miniapp/design/full-demo.html。
2. 使用微信开发者工具导入 greenchain-miniapp/ 目录。
3. 后端、AI 服务的启动说明见各目录 README。

## 验证

在 greenchain-miniapp 目录运行：

node tests/frontend-flow.test.js

本项目为工商银行“绿链融通”方案原型，用于展示绿色金融、产业链数据核验与普惠金融服务流程。
