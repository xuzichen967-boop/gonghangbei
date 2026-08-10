package com.greenchain.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
@TableName("iot_sensor_data")
public class IotSensorData {
    @TableId(type = IdType.AUTO)
    private Long id;
    private String deviceId;
    private Long farmerId;
    private String sensorType;
    private BigDecimal sensorValue;
    private String unit;
    private String location;
    private String vehiclePlate;
    private Integer isAbnormal;
    private LocalDateTime reportTime;
    @TableLogic
    private Integer deleted;
    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createdTime;
}
