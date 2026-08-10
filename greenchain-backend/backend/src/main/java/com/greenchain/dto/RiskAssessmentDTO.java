package com.greenchain.dto;

import lombok.Data;
import java.math.BigDecimal;

@Data
public class RiskAssessmentDTO {
    private Long farmerId;
    private String farmerName;
    private Integer overallRiskScore;
    private String riskLevel;
    private String creditHistory;
    private String operationStatus;
    private String iotMonitorStatus;
    private String carbonStatus;
    private BigDecimal recommendedLimit;
    private BigDecimal recommendedRate;
    private String suggestion;
}
