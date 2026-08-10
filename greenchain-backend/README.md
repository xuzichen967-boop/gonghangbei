# 绿链融通后端服务

Spring Boot 后端负责用户认证、贷款申请、银行审核、联盟共治与风险预警等业务接口。

## 环境要求

- JDK 17
- Maven 3.8+
- MySQL 8.0

## 启动

在本目录执行：

mvn spring-boot:run

服务默认运行在 8080 端口。数据库连接、JWT 与第三方服务配置见 src/main/resources/application.yml。

## 模块

- AuthController：用户登录与认证
- LoanController：贷款申请、审核与状态查询
- AllianceController：信用联盟与成员管理
- AlertController：风险预警
- AsrController：语音录入辅助
