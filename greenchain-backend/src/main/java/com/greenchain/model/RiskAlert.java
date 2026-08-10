package com.greenchain.model;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
@Entity
@Table(name = "risk_alerts")
public class RiskAlert {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(length = 100)
    private String keyword; // 关键词（如"浮宫杨梅"）

    @Column(length = 20)
    private String sentiment; // positive / negative / neutral

    @Column(columnDefinition = "TEXT")
    private String tags; // 事件标签（JSON数组字符串）

    @Column(columnDefinition = "TEXT")
    private String message; // 预警内容

    @Column(length = 50)
    private String source; // 来源平台

    @Column(name = "risk_score")
    private Double riskScore; // 风险评分 0-1

    @Column(name = "create_time", nullable = false)
    @Builder.Default
    private LocalDateTime createTime = LocalDateTime.now();

    @Column(name = "is_handled", nullable = false)
    @Builder.Default
    private Boolean isHandled = false;
}
