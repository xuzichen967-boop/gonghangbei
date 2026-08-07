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
@Table(name = "violation_records")
public class ViolationRecord {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "farmer_id", nullable = false)
    private Long farmerId;

    @Column(length = 500, nullable = false)
    private String description; // 违规描述

    @Column(length = 50)
    private String severity; // MINOR / MAJOR

    @Column(name = "is_appealed", nullable = false)
    @Builder.Default
    private Boolean isAppealed = false;

    @Column(name = "appeal_result", length = 50)
    private String appealResult; // APPROVED / REJECTED / PENDING

    @Column(name = "create_time", nullable = false)
    @Builder.Default
    private LocalDateTime createTime = LocalDateTime.now();
}
