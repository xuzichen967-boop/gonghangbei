package com.greenchain.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import lombok.Data;
import java.math.BigDecimal;

@Data
public class IotDataRequest {
    @NotBlank(message = "设备ID不能为空")
    private String deviceId;
    private Long farmerId;
    @NotBlank(message = "传感器类型不能为空")
    private String sensorType;
    @NotNull(message = "传感器数值不能为空")
    private BigDecimal sensorValue;
    private String unit;
    private String location;
    private String vehiclePlate;
    @NotNull(message = "上报时间不能为空")
    private String reportTime;
}
