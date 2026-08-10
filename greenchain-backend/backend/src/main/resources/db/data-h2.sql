-- ============================================
-- 绿链融通 - 初始化数据 (H2)
-- ============================================

-- 初始化用户数据
INSERT INTO sys_user (id, phone, password, real_name, user_type, role, status) VALUES
(1, '13800001111', '$2a$10$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36PQm2JJiHnoeBvHKrHGO2S', '张三', 1, 'FARMER', 1),
(2, '13800002222', '$2a$10$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36PQm2JJiHnoeBvHKrHGO2S', '李四', 1, 'FARMER', 1),
(3, '13900001111', '$2a$10$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36PQm2JJiHnoeBvHKrHGO2S', '王经理', 2, 'BANK_MANAGER', 1);

-- 初始化农户数据
INSERT INTO farmer (id, user_id, name, phone, region, fruit_type, planting_area, annual_sales, credit_score, geo_certification, cooperation_years) VALUES
(1, 1, '张三', '13800001111', '福建省漳州市', '杨梅', 50.00, 800000.00, 750, '漳州杨梅-国家地理标志产品', 5),
(2, 2, '李四', '13800002222', '广东省茂名市', '荔枝', 80.00, 1200000.00, 820, '茂名荔枝-国家地理标志产品', 8);

-- 初始化贷款产品
INSERT INTO loan_product (id, product_code, product_name, product_type, max_amount, min_amount, annual_rate, daily_rate, term_options, min_term, max_term, description, features) VALUES
(1, 'GLL_COLD_001', '绿色冷链专项贷', 1, 200000.00, 10000.00, 4.5000, NULL, '1095,1825', 1095, 1825,
 '专为绿色供应链冷链设备升级打造的专项贷款产品', '["低利率4.5%","期限3-5年","最高20万","支持设备租赁"]'),
(2, 'GLL_EXPRESS_001', '上市季极速周转贷', 2, 100000.00, 5000.00, NULL, 0.000200, '7,14,30', 7, 30,
 '水果上市季节专属极速周转贷款，日息仅万分之二', '["日息万分之二","最快当天放款","7/14/30天灵活期限","无抵押"]'),
(3, 'GLL_GROUP_001', '品牌信用共同体', 3, 500000.00, 50000.00, 3.8000, NULL, '365,730', 365, 730,
 '地理标志品牌联合体群体授信，团长连带责任担保', '["群体授信额度更高","利率优惠3.8%","品牌联合体担保","技术指导支持"]'),
(4, 'GLL_INSURANCE_001', '冷链品质险', 4, 100000.00, 10000.00, NULL, NULL, NULL, NULL, NULL,
 '冷链运输全程保障，运输中断赔付80%，冷库断电赔付70%', '["运输中断赔80%","冷库断电赔70%","全程温控监测","48小时极速理赔"]');

-- 初始化碳积分账户
INSERT INTO carbon_account (id, farmer_id, total_points, available_points, used_points, level) VALUES
(1, 1, 5000.00, 4500.00, 500.00, 'SILVER'),
(2, 2, 8000.00, 7200.00, 800.00, 'GOLD');

-- 初始化碳积分记录
INSERT INTO carbon_credit (id, farmer_id, points, balance_after, source, reference_no, description) VALUES
(1, 1, 3000.00, 3000.00, 'COLD_CHAIN', 'CC-2026-001', '冷链运输碳减排积分'),
(2, 1, 2000.00, 5000.00, 'ECO_PACKAGE', 'EP-2026-001', '环保包装材料使用积分'),
(3, 1, -500.00, 4500.00, 'EXCHANGE', 'LA-2026-001', '利息抵扣兑换'),
(4, 2, 5000.00, 5000.00, 'COLD_CHAIN', 'CC-2026-002', '冷链运输碳减排积分'),
(5, 2, 3000.00, 8000.00, 'LOW_CARBON', 'LC-2026-001', '低碳种植操作积分'),
(6, 2, -800.00, 7200.00, 'EXCHANGE', 'LA-2026-002', '利息抵扣兑换');

-- 初始化群体授信
INSERT INTO group_credit (id, group_name, fruit_type, region, total_credit_amount, used_amount, member_count, leader_farmer_id) VALUES
(1, '漳州杨梅产业联合体', '杨梅', '福建省漳州市', 1000000.00, 200000.00, 15, 1);

INSERT INTO group_credit_member (id, group_id, farmer_id, role, personal_limit, used_limit) VALUES
(1, 1, 1, 'LEADER', 200000.00, 100000.00);

-- 初始化IoT传感器数据示例
INSERT INTO iot_sensor_data (id, device_id, farmer_id, sensor_type, sensor_value, unit, location, vehicle_plate, is_abnormal, report_time) VALUES
(1, 'SENSOR-T001', 1, 'TEMPERATURE', 3.5000, '℃', '漳州冷链仓A区', '闽E12345', 0, '2026-06-20 08:00:00'),
(2, 'SENSOR-H001', 1, 'HUMIDITY', 88.5000, '%RH', '漳州冷链仓A区', NULL, 0, '2026-06-20 08:00:00'),
(3, 'SENSOR-T002', 2, 'TEMPERATURE', 12.0000, '℃', '茂名运输车队-01', '粤K67890', 1, '2026-06-20 09:30:00');

-- 初始化告警记录
INSERT INTO alert_record (alert_no, device_id, farmer_id, alert_type, alert_level, alert_value, threshold_min, threshold_max, location, status) VALUES
('ALT-20260620-001', 'SENSOR-T002', 2, 'TEMP_HIGH', 2, 12.0000, -5.0000, 10.0000, '茂名运输车队-01', 0);
