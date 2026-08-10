package com.greenchain.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
@TableName("loan_application")
public class LoanApplication {
    @TableId(type = IdType.AUTO)
    private Long id;
    private String applicationNo;
    private Long farmerId;
    private Long productId;
    private BigDecimal amount;
    private Integer term;
    private BigDecimal annualRate;
    private String purpose;
    private Integer status;
    private Integer riskScore;
    private String aiAssessment;
    private LocalDateTime approveTime;
    private String rejectReason;
    private LocalDateTime loanDisburseTime;
    private LocalDateTime loanRepayTime;
    private BigDecimal carbonCreditDeduct;
    private Long reviewerId;
    private String reviewerName;
    @TableLogic
    private Integer deleted;
    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createdTime;
    @TableField(fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedTime;
}
