package com.greenchain.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
@TableName("group_credit_member")
public class GroupCreditMember {
    @TableId(type = IdType.AUTO)
    private Long id;
    private Long groupId;
    private Long farmerId;
    private String role;
    private BigDecimal personalLimit;
    private BigDecimal usedLimit;
    private LocalDateTime joinTime;
    @TableLogic
    private Integer deleted;
    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createdTime;
}
