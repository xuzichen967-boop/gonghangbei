package com.greenchain.dto;

import lombok.Data;
import java.math.BigDecimal;

@Data
public class FarmerCreditAssessment {
    private Long farmerId;
    private String farmerName;
    private Integer creditScore;
    private String creditLevel;
    private BigDecimal recommendedLimit;
    private BigDecimal annualRate;
    private String riskLevel;
    private String suggestion;
}
