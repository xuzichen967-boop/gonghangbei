package com.greenchain.dto;

import lombok.Data;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
public class AlertRecordDTO {
    private Long id;
    private String alertNo;
    private String deviceId;
    private Long farmerId;
    private String alertType;
    private String alertTypeDesc;
    private Integer alertLevel;
    private BigDecimal alertValue;
    private String location;
    private Integer status;
    private String statusDesc;
    private String handleRemark;
    private LocalDateTime createdTime;
    private LocalDateTime handleTime;
}
