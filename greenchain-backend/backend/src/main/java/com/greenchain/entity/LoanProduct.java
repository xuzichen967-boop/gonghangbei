package com.greenchain.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
@TableName("loan_product")
public class LoanProduct {
    @TableId(type = IdType.AUTO)
    private Long id;
    private String productCode;
    private String productName;
    private Integer productType;
    private BigDecimal maxAmount;
    private BigDecimal minAmount;
    private BigDecimal annualRate;
    private BigDecimal dailyRate;
    private String termOptions;
    private Integer minTerm;
    private Integer maxTerm;
    private String description;
    private String features;
    private Integer status;
    @TableLogic
    private Integer deleted;
    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createdTime;
    @TableField(fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedTime;
}
