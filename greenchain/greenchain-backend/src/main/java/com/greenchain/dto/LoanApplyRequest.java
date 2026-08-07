package com.greenchain.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.math.BigDecimal;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class LoanApplyRequest {
    private BigDecimal amount;  // 金额（万元）
    private Integer termDays;    // 期限（天）
    private String purpose;       // 用途
    private String voiceText;    // 语音转文字（可选）
}
