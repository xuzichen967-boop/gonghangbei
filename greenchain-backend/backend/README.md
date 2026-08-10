# 绿链融通 - 绿色供应链金融平台后端

> 工商银行"绿链融通"绿色供应链金融方案，服务地理标志生鲜水果产业（杨梅、荔枝等），连接农户与银行客户经理。

## 技术栈

| 组件 | 版本 |
|------|------|
| Spring Boot | 3.2.5 |
| MyBatis-Plus | 3.5.6 |
| Java | 17 |
| MySQL | 8.0 |
| H2 Database | 开发环境内存数据库 |
| JWT (jjwt) | 0.12.5 |
| Knife4j (Swagger) | 4.5.0 |

## 项目结构

```
greenchain/backend/
├── pom.xml
├── Dockerfile
├── docker-compose.yml
├── README.md
└── src/main/
    ├── java/com/greenchain/
    │   ├── GreenchainApplication.java    # 启动类
    │   ├── config/                        # 配置类
    │   │   ├── WebMvcConfig.java          # Web配置(拦截器、CORS)
    │   │   ├── MyBatisPlusConfig.java     # MyBatis-Plus配置
    │   │   └── GlobalExceptionHandler.java # 全局异常处理
    │   ├── controller/                    # 控制层
    │   │   ├── AuthController.java        # 用户认证
    │   │   ├── FarmerController.java      # 农户管理
    │   │   ├── LoanController.java        # 贷款管理
    │   │   ├── CarbonController.java      # 碳积分
    │   │   ├── IotController.java         # IoT数据
    │   │   └── RiskController.java        # 风控接口
    │   ├── service/                       # 服务层
    │   │   ├── AuthService.java
    │   │   ├── FarmerService.java
    │   │   ├── LoanService.java
    │   │   ├── CarbonService.java
    │   │   ├── IotService.java
    │   │   ├── RiskService.java
    │   │   └── impl/                      # 实现类
    │   ├── mapper/                        # 数据访问层
    │   ├── entity/                        # 实体类
    │   ├── dto/                           # 数据传输对象
    │   ├── enums/                         # 枚举类
    │   ├── interceptor/                   # 拦截器
    │   │   └── JwtInterceptor.java
    │   └── util/                          # 工具类
    │       └── JwtUtil.java
    └── resources/
        ├── application.yml                # 主配置
        └── db/
            ├── schema-h2.sql              # H2建表脚本
            ├── schema-mysql.sql           # MySQL建表脚本
            ├── data-h2.sql                # H2初始数据
            └── data-mysql.sql             # MySQL初始数据
```

## 快速启动

### 1. H2内存数据库（开发环境，推荐）

```bash
cd greenchain/backend
mvn spring-boot:run -Dspring-boot.run.profiles=h2
```

启动后访问：
- 接口文档：http://localhost:8080/api/doc.html
- H2控制台：http://localhost:8080/api/h2-console（JDBC URL: `jdbc:h2:mem:greenchain`，用户名: `sa`，密码: 空）

### 2. MySQL环境（生产环境）

```bash
# 启动MySQL
docker-compose up -d mysql

# 等待MySQL就绪后启动应用
mvn spring-boot:run -Dspring-boot.run.profiles=mysql
```

### 3. Docker部署（全部容器化）

```bash
docker-compose up -d
```

## API接口文档

> 基础路径: `/api`，需认证的接口需在请求头携带 `Authorization: Bearer {token}`

---

### 一、用户认证模块 (`/auth`)

#### 1.1 发送短信验证码
```
POST /api/auth/sms/send
```
**请求体：**
```json
{ "phone": "13800001111" }
```
**响应：**
```json
{ "code": 200, "message": "success", "data": null }
```

#### 1.2 农户注册
```
POST /api/auth/farmer/register
```
**请求体：**
```json
{
  "phone": "13800001111",
  "code": "123456",
  "name": "张三",
  "idCard": "350600199001011234",
  "region": "福建省漳州市",
  "address": "漳州市芗城区XX路XX号",
  "fruitType": "杨梅"
}
```
**响应：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "token": "eyJhbGciOiJIUzI1NiJ9...",
    "userId": 1,
    "name": "张三",
    "userType": 1,
    "role": "FARMER"
  }
}
```

#### 1.3 农户登录
```
POST /api/auth/farmer/login
```
**请求体：**
```json
{
  "phone": "13800001111",
  "code": "123456"
}
```

#### 1.4 银行经理登录
```
POST /api/auth/bank/login
```
**请求体：**
```json
{
  "phone": "13900001111",
  "password": "123456"
}
```

---

### 二、农户管理模块 (`/farmer`) ⚡需认证

#### 2.1 查询农户详情
```
GET /api/farmer/{id}
```

#### 2.2 农户列表
```
GET /api/farmer/list?page=1&size=10
```

#### 2.3 更新农户信息
```
PUT /api/farmer/update
```
**请求体：**
```json
{
  "id": 1,
  "plantingArea": 60.00,
  "annualSales": 900000.00,
  "region": "福建省漳州市",
  "fruitType": "杨梅"
}
```

#### 2.4 农户信用评估
```
GET /api/farmer/{id}/credit-assess
```
**响应：**
```json
{
  "code": 200,
  "data": {
    "farmerId": 1,
    "farmerName": "张三",
    "creditScore": 820,
    "creditLevel": "AA",
    "recommendedLimit": 100000.00,
    "annualRate": 3.8,
    "riskLevel": "低",
    "suggestion": "建议批准贷款申请"
  }
}
```

---

### 三、贷款管理模块 (`/loan`)

#### 3.1 查询贷款产品列表（无需认证）
```
GET /api/loan/products
```

**四大贷款产品：**

| 产品 | 编码 | 最高额度 | 利率 | 期限 |
|------|------|----------|------|------|
| 绿色冷链专项贷 | GLL_COLD_001 | 20万 | 年化4.5% | 3-5年 |
| 上市季极速周转贷 | GLL_EXPRESS_001 | 10万 | 日息万分之二 | 7/14/30天 |
| 品牌信用共同体 | GLL_GROUP_001 | 50万 | 年化3.8% | 1-2年 |
| 冷链品质险 | GLL_INSURANCE_001 | 10万 | - | 运输中断赔80%/断电赔70% |

#### 3.2 提交贷款申请 ⚡需认证
```
POST /api/loan/apply
```
**请求体：**
```json
{
  "farmerId": 1,
  "productId": 1,
  "amount": 100000,
  "term": 1095,
  "purpose": "购置冷链运输车辆"
}
```

#### 3.3 查询农户贷款列表 ⚡需认证
```
GET /api/loan/my-applications/{farmerId}
```

#### 3.4 查询贷款详情 ⚡需认证
```
GET /api/loan/application/{id}
```

#### 3.5 审批通过 ⚡需认证
```
POST /api/loan/approve/{id}?reviewerId=3&reviewerName=王经理
```

#### 3.6 审批拒绝 ⚡需认证
```
POST /api/loan/reject/{id}?reviewerId=3&reviewerName=王经理&reason=信用评分不足
```

---

### 四、碳积分模块 (`/carbon`) ⚡需认证

#### 4.1 查询碳积分账户
```
GET /api/carbon/account/{farmerId}
```
**响应：**
```json
{
  "code": 200,
  "data": {
    "farmerId": 1,
    "totalPoints": 5000.00,
    "availablePoints": 4500.00,
    "usedPoints": 500.00,
    "level": "SILVER",
    "interestDeductAmount": 45.00
  }
}
```

#### 4.2 查询积分记录
```
GET /api/carbon/records/{farmerId}?page=1&size=20
```

#### 4.3 积分兑换利息抵扣（100积分=1元）
```
POST /api/carbon/exchange
```
**请求体：**
```json
{
  "farmerId": 1,
  "points": 500,
  "referenceNo": "LA-2026-001"
}
```

---

### 五、IoT数据模块 (`/iot`)

#### 5.1 接收传感器数据（无需认证）
```
POST /api/iot/data/receive
```
**请求体：**
```json
{
  "deviceId": "SENSOR-T001",
  "farmerId": 1,
  "sensorType": "TEMPERATURE",
  "sensorValue": 3.5,
  "unit": "℃",
  "location": "漳州冷链仓A区",
  "vehiclePlate": "闽E12345",
  "reportTime": "2026-06-20 08:00:00"
}
```
**告警阈值：**
- 温度：-5℃ ~ 10℃
- 湿度：80% ~ 95%RH
- 超阈值自动生成告警记录

#### 5.2 查询传感器历史数据
```
GET /api/iot/data/history?deviceId=SENSOR-T001&page=1&size=20
```

#### 5.3 查询告警列表 ⚡需认证
```
GET /api/iot/alerts?farmerId=1&status=0
```
status: 0-未处理, 1-已确认, 2-已处理

#### 5.4 处理告警 ⚡需认证
```
POST /api/iot/alerts/{id}/handle?remark=已联系农户处理温度异常
```

---

### 六、风控接口 (`/risk`)（无需认证）

#### 6.1 获取农户风控评估报告
```
GET /api/risk/assessment/{farmerId}
```
**响应：**
```json
{
  "code": 200,
  "data": {
    "farmerId": 1,
    "farmerName": "张三",
    "overallRiskScore": 78,
    "riskLevel": "低风险",
    "creditHistory": "信用评分750，历史表现良好",
    "operationStatus": "亩产值16000元/亩，经营稳定",
    "iotMonitorStatus": "异常记录1次，监控正常",
    "carbonStatus": "累计碳积分5000，绿色环保表现优秀",
    "recommendedLimit": 150000.00,
    "recommendedRate": 4.0,
    "suggestion": "该农户综合风险可控，建议批准贷款申请"
  }
}
```

**风控评分维度：**
| 维度 | 满分 | 数据来源 |
|------|------|----------|
| 信用历史 | 30分 | 农户信用评分、合作年限 |
| 经营状况 | 25分 | 种植面积、年销售额、亩产值 |
| IoT监控 | 25分 | 传感器异常记录数 |
| 碳积分 | 20分 | 累计碳积分量 |

---

## 数据库设计

### 核心表

| 表名 | 说明 |
|------|------|
| sys_user | 用户表（农户+银行经理） |
| farmer | 农户信息表 |
| loan_product | 贷款产品表 |
| loan_application | 贷款申请表 |
| carbon_account | 碳积分账户表 |
| carbon_credit | 碳积分流水表 |
| iot_sensor_data | IoT传感器数据表 |
| alert_record | 告警记录表 |
| sms_code | 短信验证码表 |
| group_credit | 群体授信表（品牌信用共同体） |
| group_credit_member | 群体授信成员表 |

## 测试账号

| 角色 | 手机号 | 密码/验证码 |
|------|--------|-------------|
| 农户-张三 | 13800001111 | 短信验证码（调用发送接口获取） |
| 农户-李四 | 13800002222 | 短信验证码 |
| 银行经理-王经理 | 13900001111 | 123456 |

## 碳积分规则

| 操作 | 积分 |
|------|------|
| 冷链运输（全程温控达标） | +3000/次 |
| 环保包装材料使用 | +2000/次 |
| 低碳种植操作 | +3000/次 |
| 兑换利息抵扣 | -100积分/元 |

**积分等级：**
- BRONZE: 0-999分
- SILVER: 1000-4999分
- GOLD: 5000-9999分
- PLATINUM: 10000+分
