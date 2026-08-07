package com.greenchain.config;

import com.greenchain.model.Alliance;
import com.greenchain.model.AllianceMember;
import com.greenchain.model.User;
import com.greenchain.repository.AllianceMemberRepository;
import com.greenchain.repository.AllianceRepository;
import com.greenchain.repository.UserRepository;
import org.springframework.boot.CommandLineRunner;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.stereotype.Component;

import java.time.LocalDateTime;
import java.util.Arrays;

/**
 * 启动时自动插入Demo数据
 * 三个角色账号：
 *   农户：farmer01 / 123456
 *   银行：bank01 / 123456
 *   联盟：alliance01 / 123456
 */
@Component
public class DataInitializer implements CommandLineRunner {

    private final UserRepository userRepo;
    private final AllianceRepository allianceRepo;
    private final AllianceMemberRepository memberRepo;
    private final BCryptPasswordEncoder encoder = new BCryptPasswordEncoder();

    public DataInitializer(UserRepository userRepo,
                           AllianceRepository allianceRepo,
                           AllianceMemberRepository memberRepo) {
        this.userRepo = userRepo;
        this.allianceRepo = allianceRepo;
        this.memberRepo = memberRepo;
    }

    @Override
    public void run(String... args) {
        // 清空旧数据（开发环境）
        memberRepo.deleteAll();
        allianceRepo.deleteAll();
        userRepo.deleteAll();

        // 1. 创建联盟
        Alliance fgonAlliance = Alliance.builder()
                .name("浮宫杨梅品牌信用共同体")
                .region("福建漳州龙海区浮宫镇")
                .isFrozen(false)
                .totalQuota(new java.math.BigDecimal("5000"))
                .createTime(LocalDateTime.now())
                .build();
        allianceRepo.save(fgonAlliance);

        // 2. 创建用户
        User farmer = User.builder()
                .username("farmer01")
                .password(encoder.encode("123456"))
                .role("FARMER")
                .realName("张三（示范农户）")
                .phone("13800138000")
                .allianceId(fgonAlliance.getId())
                .createTime(LocalDateTime.now())
                .build();

        User bank = User.builder()
                .username("bank01")
                .password(encoder.encode("123456"))
                .role("BANK")
                .realName("工商银行漳州分行")
                .createTime(LocalDateTime.now())
                .build();

        User allianceAdmin = User.builder()
                .username("alliance01")
                .password(encoder.encode("123456"))
                .role("ALLIANCE")
                .realName("浮宫杨梅合作社")
                .allianceId(fgonAlliance.getId())
                .createTime(LocalDateTime.now())
                .build();

        userRepo.saveAll(Arrays.asList(farmer, bank, allianceAdmin));

        // 3. 创建联盟成员关系
        AllianceMember member = AllianceMember.builder()
                .farmerId(farmer.getId())
                .allianceId(fgonAlliance.getId())
                .isCleanCertified(false)
                .joinTime(LocalDateTime.now())
                .isBlacklisted(false)
                .build();
        memberRepo.save(member);

        System.out.println("========================================");
        System.out.println("  绿链融通 Demo 数据初始化完成！");
        System.out.println("  农户账号：farmer01 / 123456");
        System.out.println("  银行账号：bank01 / 123456");
        System.out.println("  联盟账号：alliance01 / 123456");
        System.out.println("========================================");
    }
}
