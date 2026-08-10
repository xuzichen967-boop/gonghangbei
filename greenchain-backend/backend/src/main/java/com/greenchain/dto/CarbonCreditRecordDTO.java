package com.greenchain.dto;

import lombok.Data;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
public class CarbonCreditRecordDTO {
    private Long id;
    private Long farmerId;
    private BigDecimal points;
    private BigDecimal balanceAfter;
    private String source;
    private String sourceDesc;
    private String referenceNo;
    private String description;
    private LocalDateTime createdTime;
}
