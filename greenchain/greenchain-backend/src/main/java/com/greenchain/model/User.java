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
@Table(name = "users")
public class User {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(unique = true, nullable = false)
    private String username;

    @Column(nullable = false)
    private String password;

    @Column(nullable = false)
    private String role; // FARMER / BANK / ALLIANCE

    private String phone;
    private String realName;

    @Column(name = "alliance_id")
    private Long allianceId; // 所属联盟ID

    @Builder.Default
    private LocalDateTime createTime = LocalDateTime.now();
}
