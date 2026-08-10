package com.greenchain.dto;

import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.NotNull;
import lombok.Data;
import java.math.BigDecimal;

@Data
public class LoanApplicationRequest {
    @NotNull(message = "农户ID不能为空")
    private Long farmerId;
    @NotNull(message = "产品ID不能为空")
    private Long productId;
    @NotNull(message = "申请金额不能为空")
    @DecimalMin(value = "1000", message = "最低申请金额为1000元")
    private BigDecimal amount;
    private Integer term;
    private String purpose;
}
