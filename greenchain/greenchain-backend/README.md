# 绿链融通 —— Spring Boot 后端

## 项目简介

工商银行"绿链融通"地理标志生鲜水果产业绿色供应链金融方案的后端服务。

## 技术栈

- Java 17 + Spring Boot 3.2.5
- Spring Data JPA + MySQL 8.0
- JWT 认证（jjwt 0.11.5）
- Spring Security（无状态Session）
- Lombok
- SpringDoc OpenAPI（Swagger UI）

## 快速开始

### 1. 环境准备

- JDK 17+
- Maven 3.8+
- MySQL 8.0+（创建数据库 `greenchain`）

### 2. 修改配置

编辑 `src/main/resources/application.yml`：

```yaml
spring:
  datasource:
    url: jdbc:mysql://localhost:3306/greenchain?useSSL=false&serverTimezone=Asia/Shanghai
    username: 你的用户名
    password: 你的密码
```

### 3. 启动

```bash
cd greenchain-backend
mvn spring-boot:run
```

服务默认监听 `http://localhost:8080`

### 4. 验证

访问 Swagger UI：`http://localhost:8080/swagger-ui.html`

## Demo 账号（自动初始化）

| 角色 | 用户名 | 密码 | 说明 |
|------|--------|------|------|
| 农户 | farmer01 | 123456 | 示范农户（张三） |
| 银行 | bank01 | 123456 | 工商银行漳州分行 |
| 联盟 | alliance01 | 123456 | 浮宫杨梅合作社 |

## API 清单

### 认证
- `POST /api/auth/login` — 登录（返回JWT Token）
- `POST /api/auth/register` — 注册

### 贷款
- `POST /api/loan/apply` — 农户提交申请
- `POST /api/loan/review/{id}` — 银行审批
- `GET /api/loan/my` — 农户查看我的贷款
- `GET /api/loan/pending` — 银行获取待审批
- `GET /api/loan/alliance/check` — 检查联盟冻结状态

### 联盟
- `POST /api/alliance/violation/{farmerId}` — 上报违规（触发连坐）
- `GET /api/alliance/members/{allianceId}` — 成员列表
- `GET /api/alliance/list` — 所有联盟状态
- `GET /api/alliance/bypass/{farmerId}` — 绿色通道检查

### 舆情预警
- `POST /api/alert/push` — 接收预警推送
- `GET /api/alert/unhandled` — 未处理预警
- `GET /api/alert/recent` — 最近10条预警
- `POST /api/alert/handle/{id}` — 标记已处理

### 语音识别
- `POST /api/asr` — 上传音频文件，返回识别文本

## 数据库表结构

自动建表（JPA ddl-auto=update）：
- `users` — 用户表
- `loan_applications` — 贷款申请表
- `alliances` — 品牌信用共同体表
- `alliance_members` — 联盟成员关系表
- `risk_alerts` — 舆情预警表
- `violation_records` — 违规记录表

## 与前端对接

微信小程序 `app.js` 中修改：
```javascript
globalData: {
  baseUrl: 'http://你的局域网IP:8080/api'
}
```

## 与 AI 模块对接

确保 `greenchain-ai` 的 Flask 服务运行在 `localhost:5000`，
后端通过 `application.yml` 中的 `lstm.url` 配置调用。
