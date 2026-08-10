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
@Table(name = "alliance_members")
public class AllianceMember {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "farmer_id", nullable = false)
    private Long farmerId;

    @Column(name = "alliance_id", nullable = false)
    private Long allianceId;

    @Column(name = "is_clean_certified", nullable = false)
    @Builder.Default
    private Boolean isCleanCertified = false; // 是否有"无违规证明"

    @Column(name = "join_time", nullable = false)
    @Builder.Default
    private LocalDateTime joinTime = LocalDateTime.now();

    @Column(name = "is_blacklisted", nullable = false)
    @Builder.Default
    private Boolean isBlacklisted = false;
}
