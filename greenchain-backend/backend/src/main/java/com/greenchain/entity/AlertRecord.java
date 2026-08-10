package com.greenchain.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
@TableName("alert_record")
public class AlertRecord {
    @TableId(type = IdType.AUTO)
    private Long id;
    private String alertNo;
    private String deviceId;
    private Long farmerId;
    private String alertType;
    private Integer alertLevel;
    private BigDecimal alertValue;
    private BigDecimal thresholdMin;
    private BigDecimal thresholdMax;
    private String location;
    private Integer status;
    private Long handlerId;
    private LocalDateTime handleTime;
    private String handleRemark;
    @TableLogic
    private Integer deleted;
    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createdTime;
}
