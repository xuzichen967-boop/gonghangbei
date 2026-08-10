package com.greenchain.dto;

import lombok.Data;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
public class IotDataDTO {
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
}
