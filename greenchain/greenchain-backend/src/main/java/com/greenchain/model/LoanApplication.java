package com.greenchain.model;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
@Entity
@Table(name = "loan_applications")
public class LoanApplication {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "farmer_id", nullable = false)
    private Long farmerId;

    @Column(nullable = false, precision = 12, scale = 2)
    private BigDecimal amount; // 申请金额（万元）

    @Column(name = "term_days", nullable = false)
    private Integer termDays; // 期限（天）

    @Column(nullable = false, length = 500)
    private String purpose; // 用途

    @Column(length = 50)
    @Builder.Default
    private String status = "PENDING"; // PENDING / APPROVED / REJECTED / DISBURSED

    @Column(name = "voice_text", length = 2000)
    private String voiceText; // 语音转文字内容

    @Column(name = "reject_reason", length = 500)
    private String rejectReason;

    @Column(name = "create_time", nullable = false)
    @Builder.Default
    private LocalDateTime createTime = LocalDateTime.now();

    @Column(name = "review_time")
    private LocalDateTime reviewTime;

    @Column(name = "reviewed_by")
    private Long reviewedBy; // 审批人ID
}
