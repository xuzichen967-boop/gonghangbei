package com.greenchain.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
@TableName("carbon_credit")
public class CarbonCredit {
    @TableId(type = IdType.AUTO)
    private Long id;
    private Long farmerId;
    private BigDecimal points;
    private BigDecimal balanceAfter;
    private String source;
    private String referenceNo;
    private String description;
    @TableLogic
    private Integer deleted;
    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createdTime;
}
