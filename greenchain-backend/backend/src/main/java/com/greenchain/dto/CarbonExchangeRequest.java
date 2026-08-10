package com.greenchain.dto;

import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.NotNull;
import lombok.Data;
import java.math.BigDecimal;

@Data
public class CarbonExchangeRequest {
    @NotNull(message = "农户ID不能为空")
    private Long farmerId;
    @NotNull(message = "兑换积分数不能为空")
    @DecimalMin(value = "100", message = "最低兑换100积分")
    private BigDecimal points;
    private String referenceNo;
}
