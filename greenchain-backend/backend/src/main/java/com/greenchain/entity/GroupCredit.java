package com.greenchain.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
@TableName("group_credit")
public class GroupCredit {
    @TableId(type = IdType.AUTO)
    private Long id;
    private String groupName;
    private String fruitType;
    private String region;
    private BigDecimal totalCreditAmount;
    private BigDecimal usedAmount;
    private Integer memberCount;
    private Long leaderFarmerId;
    private Integer status;
    @TableLogic
    private Integer deleted;
    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createdTime;
    @TableField(fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedTime;
}
