package com.greenchain.dto;

import lombok.Data;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
public class LoanApplicationDTO {
    private Long id;
    private String applicationNo;
    private Long farmerId;
    private String farmerName;
    private Long productId;
    private String productName;
    private Integer productType;
    private BigDecimal amount;
    private Integer term;
    private BigDecimal annualRate;
    private BigDecimal dailyRate;
    private String purpose;
    private Integer status;
    private String statusDesc;
    private Integer riskScore;
    private String aiAssessment;
    private BigDecimal carbonCreditDeduct;
    private String reviewerName;
    private String rejectReason;
    private LocalDateTime createdTime;
    private LocalDateTime approveTime;
    private LocalDateTime loanDisburseTime;
}
