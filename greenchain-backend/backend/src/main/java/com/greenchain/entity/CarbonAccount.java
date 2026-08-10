package com.greenchain.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
@TableName("carbon_account")
public class CarbonAccount {
    @TableId(type = IdType.AUTO)
    private Long id;
    private Long farmerId;
    private BigDecimal totalPoints;
    private BigDecimal availablePoints;
    private BigDecimal usedPoints;
    private String level;
    @TableLogic
    private Integer deleted;
    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createdTime;
    @TableField(fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedTime;
}
