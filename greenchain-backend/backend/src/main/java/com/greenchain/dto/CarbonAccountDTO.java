package com.greenchain.dto;

import lombok.Data;
import java.math.BigDecimal;

@Data
public class CarbonAccountDTO {
    private Long farmerId;
    private BigDecimal totalPoints;
    private BigDecimal availablePoints;
    private BigDecimal usedPoints;
    private String level;
    private BigDecimal interestDeductAmount;
}
