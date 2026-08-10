-- ============================================
-- 绿链融通 - MySQL建表脚本
-- ============================================

CREATE TABLE IF NOT EXISTS sys_user (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    phone VARCHAR(20) NOT NULL UNIQUE,
    password VARCHAR(255),
    real_name VARCHAR(50),
    user_type INT NOT NULL DEFAULT 1 COMMENT '1-农户 2-银行经理',
    role VARCHAR(50) DEFAULT 'FARMER',
    status INT NOT NULL DEFAULT 1 COMMENT '0-禁用 1-正常',
    avatar_url VARCHAR(500),
    last_login_time DATETIME,
    deleted INT DEFAULT 0,
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_phone (phone),
    INDEX idx_user_type (user_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS farmer (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    name VARCHAR(50) NOT NULL,
    id_card VARCHAR(18),
    phone VARCHAR(20) NOT NULL,
    region VARCHAR(100) COMMENT '所在地区',
    address VARCHAR(200) COMMENT '详细地址',
    planting_area DECIMAL(10,2) COMMENT '种植面积(亩)',
    fruit_type VARCHAR(50) COMMENT '主要水果品种',
    annual_sales DECIMAL(15,2) COMMENT '年销售额(元)',
    credit_score INT DEFAULT 0 COMMENT '信用评分 0-1000',
    geo_certification VARCHAR(100) COMMENT '地理标志认证',
    cooperation_years INT DEFAULT 0 COMMENT '合作年限',
    bank_account VARCHAR(30) COMMENT '银行账户',
    status INT DEFAULT 1 COMMENT '0-未审核 1-正常 2-冻结',
    deleted INT DEFAULT 0,
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_user_id (user_id),
    INDEX idx_phone (phone),
    INDEX idx_credit_score (credit_score)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS loan_product (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    product_code VARCHAR(50) NOT NULL UNIQUE,
    product_name VARCHAR(100) NOT NULL,
    product_type INT NOT NULL COMMENT '1-绿色冷链专项贷 2-上市季极速周转贷 3-品牌信用共同体 4-冷链品质险',
    max_amount DECIMAL(15,2) COMMENT '最高额度(元)',
    min_amount DECIMAL(15,2) COMMENT '最低额度(元)',
    annual_rate DECIMAL(8,4) COMMENT '年化利率',
    daily_rate DECIMAL(8,6) COMMENT '日利率',
    term_options VARCHAR(200) COMMENT '可选期限(天),逗号分隔',
    min_term INT COMMENT '最短期限(天)',
    max_term INT COMMENT '最长期限(天)',
    description VARCHAR(1000),
    features JSON COMMENT '产品特色',
    status INT DEFAULT 1 COMMENT '0-下架 1-上架',
    deleted INT DEFAULT 0,
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS loan_application (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    application_no VARCHAR(50) NOT NULL UNIQUE,
    farmer_id BIGINT NOT NULL,
    product_id BIGINT NOT NULL,
    amount DECIMAL(15,2) NOT NULL COMMENT '申请金额(元)',
    term INT COMMENT '贷款期限(天)',
    annual_rate DECIMAL(8,4) COMMENT '适用利率',
    purpose VARCHAR(500) COMMENT '贷款用途',
    status INT DEFAULT 0 COMMENT '0-待审核 1-审核中 2-已通过 3-已拒绝 4-已放款 5-已结清',
    risk_score INT COMMENT '风险评分',
    ai_assessment VARCHAR(2000) COMMENT 'AI评估结果',
    approve_time DATETIME,
    reject_reason VARCHAR(500),
    loan_disburse_time DATETIME,
    loan_repay_time DATETIME,
    carbon_credit_deduct DECIMAL(10,2) COMMENT '碳积分抵扣利息(元)',
    reviewer_id BIGINT COMMENT '审核人ID',
    reviewer_name VARCHAR(50),
    deleted INT DEFAULT 0,
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE INDEX uk_application_no (application_no),
    INDEX idx_farmer_id (farmer_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS carbon_credit (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    farmer_id BIGINT NOT NULL,
    points DECIMAL(12,2) NOT NULL COMMENT '积分变动值(正数增加,负数消耗)',
    balance_after DECIMAL(12,2) NOT NULL COMMENT '变动后余额',
    source VARCHAR(50) NOT NULL COMMENT '来源: COLD_CHAIN/ECO_PACKAGE/LOW_CARBON/EXCHANGE',
    reference_no VARCHAR(50) COMMENT '关联单号',
    description VARCHAR(500),
    deleted INT DEFAULT 0,
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_farmer_id (farmer_id),
    INDEX idx_source (source)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS carbon_account (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    farmer_id BIGINT NOT NULL UNIQUE,
    total_points DECIMAL(12,2) DEFAULT 0 COMMENT '累计积分',
    available_points DECIMAL(12,2) DEFAULT 0 COMMENT '可用积分',
    used_points DECIMAL(12,2) DEFAULT 0 COMMENT '已使用积分',
    level VARCHAR(20) DEFAULT 'BRONZE' COMMENT '等级: BRONZE/SILVER/GOLD/PLATINUM',
    deleted INT DEFAULT 0,
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS iot_sensor_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    device_id VARCHAR(50) NOT NULL COMMENT '设备ID',
    farmer_id BIGINT COMMENT '关联农户',
    sensor_type VARCHAR(30) NOT NULL COMMENT '传感器类型: TEMPERATURE/HUMIDITY/POWER',
    sensor_value DECIMAL(10,4) NOT NULL COMMENT '传感器数值',
    unit VARCHAR(20) COMMENT '单位',
    location VARCHAR(200) COMMENT '位置信息',
    vehicle_plate VARCHAR(20) COMMENT '运输车辆牌号',
    is_abnormal INT DEFAULT 0 COMMENT '0-正常 1-异常',
    report_time DATETIME NOT NULL COMMENT '数据上报时间',
    deleted INT DEFAULT 0,
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_device_id (device_id),
    INDEX idx_farmer_id (farmer_id),
    INDEX idx_report_time (report_time),
    INDEX idx_abnormal (is_abnormal)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS alert_record (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    alert_no VARCHAR(50) NOT NULL UNIQUE,
    device_id VARCHAR(50) NOT NULL,
    farmer_id BIGINT,
    alert_type VARCHAR(50) NOT NULL COMMENT 'TEMP_HIGH/TEMP_LOW/HUMIDITY_HIGH/POWER_OUT',
    alert_level INT DEFAULT 1 COMMENT '1-一般 2-重要 3-紧急',
    alert_value DECIMAL(10,4) COMMENT '告警数值',
    threshold_min DECIMAL(10,4) COMMENT '阈值下限',
    threshold_max DECIMAL(10,4) COMMENT '阈值上限',
    location VARCHAR(200),
    status INT DEFAULT 0 COMMENT '0-未处理 1-已确认 2-已处理',
    handler_id BIGINT COMMENT '处理人ID',
    handle_time DATETIME,
    handle_remark VARCHAR(500),
    deleted INT DEFAULT 0,
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE INDEX uk_alert_no (alert_no),
    INDEX idx_farmer_id (farmer_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS sms_code (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    phone VARCHAR(20) NOT NULL,
    code VARCHAR(10) NOT NULL,
    used INT DEFAULT 0 COMMENT '0-未使用 1-已使用',
    expire_time DATETIME NOT NULL,
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_phone (phone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS group_credit (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    group_name VARCHAR(100) NOT NULL COMMENT '团体名称',
    fruit_type VARCHAR(50) COMMENT '水果品种',
    region VARCHAR(100) COMMENT '所在地区',
    total_credit_amount DECIMAL(15,2) COMMENT '总授信额度',
    used_amount DECIMAL(15,2) DEFAULT 0 COMMENT '已使用额度',
    member_count INT DEFAULT 0 COMMENT '成员数量',
    leader_farmer_id BIGINT COMMENT '团长农户ID',
    status INT DEFAULT 1,
    deleted INT DEFAULT 0,
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS group_credit_member (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    group_id BIGINT NOT NULL,
    farmer_id BIGINT NOT NULL,
    role VARCHAR(20) DEFAULT 'MEMBER' COMMENT 'LEADER-团长, MEMBER-成员',
    personal_limit DECIMAL(15,2) COMMENT '个人额度',
    used_limit DECIMAL(15,2) DEFAULT 0 COMMENT '已使用额度',
    join_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    deleted INT DEFAULT 0,
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_group_id (group_id),
    INDEX idx_farmer_id (farmer_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
