package com.greenchain.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.greenchain.dto.*;
import com.greenchain.entity.AlertRecord;
import com.greenchain.entity.IotSensorData;
import com.greenchain.mapper.AlertRecordMapper;
import com.greenchain.mapper.IotSensorDataMapper;
import com.greenchain.service.IotService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.atomic.AtomicLong;

@Service
public class IotServiceImpl implements IotService {

    @Autowired
    private IotSensorDataMapper iotSensorDataMapper;
    @Autowired
    private AlertRecordMapper alertRecordMapper;

    @Value("${iot.temperature.min:-5}")
    private double tempMin;
    @Value("${iot.temperature.max:10}")
    private double tempMax;
    @Value("${iot.humidity.min:80}")
    private double humidMin;
    @Value("${iot.humidity.max:95}")
    private double humidMax;

    private static final AtomicLong ALERT_SEQ = new AtomicLong(1);

    @Override
    @Transactional
    public void receiveData(IotDataRequest request) {
        IotSensorData data = new IotSensorData();
        data.setDeviceId(request.getDeviceId());
        data.setFarmerId(request.getFarmerId());
        data.setSensorType(request.getSensorType());
        data.setSensorValue(request.getSensorValue());
        data.setUnit(request.getUnit());
        data.setLocation(request.getLocation());
        data.setVehiclePlate(request.getVehiclePlate());
        data.setReportTime(LocalDateTime.parse(request.getReportTime(),
                DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")));

        // 异常检测
        boolean abnormal = false;
        String alertType = null;

        if ("TEMPERATURE".equals(request.getSensorType())) {
            double val = request.getSensorValue().doubleValue();
            if (val > tempMax) { abnormal = true; alertType = "TEMP_HIGH"; }
            else if (val < tempMin) { abnormal = true; alertType = "TEMP_LOW"; }
        } else if ("HUMIDITY".equals(request.getSensorType())) {
            double val = request.getSensorValue().doubleValue();
            if (val > humidMax) { abnormal = true; alertType = "HUMIDITY_HIGH"; }
        }

        data.setIsAbnormal(abnormal ? 1 : 0);
        iotSensorDataMapper.insert(data);

        // 生成告警
        if (abnormal) {
            String alertNo = "ALT" + LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyyMMddHHmmss"))
                    + String.format("%03d", ALERT_SEQ.getAndIncrement() % 1000);

            AlertRecord alert = new AlertRecord();
            alert.setAlertNo(alertNo);
            alert.setDeviceId(request.getDeviceId());
            alert.setFarmerId(request.getFarmerId());
            alert.setAlertType(alertType);
            alert.setAlertLevel(val2Level(request.getSensorValue(), request.getSensorType()));
            alert.setAlertValue(request.getSensorValue());
            alert.setLocation(request.getLocation());
            alert.setStatus(0);

            if ("TEMPERATURE".equals(request.getSensorType())) {
                alert.setThresholdMin(BigDecimal.valueOf(tempMin));
                alert.setThresholdMax(BigDecimal.valueOf(tempMax));
            } else {
                alert.setThresholdMin(BigDecimal.valueOf(humidMin));
                alert.setThresholdMax(BigDecimal.valueOf(humidMax));
            }

            alertRecordMapper.insert(alert);
            System.out.println("[ALERT] 告警生成: " + alertNo + " 类型=" + alertType
                    + " 值=" + request.getSensorValue() + " 位置=" + request.getLocation());
        }
    }

    private int val2Level(BigDecimal val, String type) {
        if ("TEMPERATURE".equals(type)) {
            double v = val.doubleValue();
            if (v > 15 || v < -10) return 3; // 紧急
            if (v > 12 || v < -7) return 2; // 重要
            return 1; // 一般
        }
        return 1;
    }

    @Override
    public List<IotDataDTO> getHistory(String deviceId, Integer page, Integer size) {
        Page<IotSensorData> pageObj = new Page<>(page == null ? 1 : page, size == null ? 20 : size);
        LambdaQueryWrapper<IotSensorData> wrapper = new LambdaQueryWrapper<>();
        if (deviceId != null && !deviceId.isEmpty()) {
            wrapper.eq(IotSensorData::getDeviceId, deviceId);
        }
        wrapper.orderByDesc(IotSensorData::getReportTime);
        Page<IotSensorData> result = iotSensorDataMapper.selectPage(pageObj, wrapper);

        List<IotDataDTO> list = new ArrayList<>();
        result.getRecords().forEach(d -> {
            IotDataDTO dto = new IotDataDTO();
            dto.setId(d.getId());
            dto.setDeviceId(d.getDeviceId());
            dto.setFarmerId(d.getFarmerId());
            dto.setSensorType(d.getSensorType());
            dto.setSensorValue(d.getSensorValue());
            dto.setUnit(d.getUnit());
            dto.setLocation(d.getLocation());
            dto.setVehiclePlate(d.getVehiclePlate());
            dto.setIsAbnormal(d.getIsAbnormal());
            dto.setReportTime(d.getReportTime());
            list.add(dto);
        });
        return list;
    }

    @Override
    public List<AlertRecordDTO> getAlerts(Long farmerId, Integer status) {
        LambdaQueryWrapper<AlertRecord> wrapper = new LambdaQueryWrapper<>();
        if (farmerId != null) wrapper.eq(AlertRecord::getFarmerId, farmerId);
        if (status != null) wrapper.eq(AlertRecord::getStatus, status);
        wrapper.orderByDesc(AlertRecord::getCreatedTime);
        List<AlertRecord> records = alertRecordMapper.selectList(wrapper);

        List<AlertRecordDTO> list = new ArrayList<>();
        records.forEach(r -> {
            AlertRecordDTO dto = new AlertRecordDTO();
            dto.setId(r.getId());
            dto.setAlertNo(r.getAlertNo());
            dto.setDeviceId(r.getDeviceId());
            dto.setFarmerId(r.getFarmerId());
            dto.setAlertType(r.getAlertType());
            dto.setAlertTypeDesc(alertTypeDesc(r.getAlertType()));
            dto.setAlertLevel(r.getAlertLevel());
            dto.setAlertValue(r.getAlertValue());
            dto.setLocation(r.getLocation());
            dto.setStatus(r.getStatus());
            dto.setStatusDesc(statusDesc(r.getStatus()));
            dto.setHandleRemark(r.getHandleRemark());
            dto.setCreatedTime(r.getCreatedTime());
            dto.setHandleTime(r.getHandleTime());
            list.add(dto);
        });
        return list;
    }

    @Override
    @Transactional
    public void handleAlert(Long alertId, String remark) {
        AlertRecord record = alertRecordMapper.selectById(alertId);
        if (record == null) throw new RuntimeException("告警记录不存在");
        record.setStatus(2);
        record.setHandleRemark(remark);
        record.setHandleTime(LocalDateTime.now());
        alertRecordMapper.updateById(record);
    }

    private String alertTypeDesc(String type) {
        if (type == null) return "";
        switch (type) {
            case "TEMP_HIGH": return "温度过高";
            case "TEMP_LOW": return "温度过低";
            case "HUMIDITY_HIGH": return "湿度过高";
            case "POWER_OUT": return "断电告警";
            default: return type;
        }
    }

    private String statusDesc(int status) {
        switch (status) {
            case 0: return "未处理";
            case 1: return "已确认";
            case 2: return "已处理";
            default: return "未知";
        }
    }
}
