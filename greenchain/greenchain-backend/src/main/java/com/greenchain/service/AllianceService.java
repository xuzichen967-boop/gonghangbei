package com.greenchain.service;

import com.greenchain.model.Alliance;
import com.greenchain.model.AllianceMember;
import com.greenchain.model.ViolationRecord;
import com.greenchain.repository.AllianceMemberRepository;
import com.greenchain.repository.AllianceRepository;
import com.greenchain.repository.ViolationRecordRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

@Service
public class AllianceService {

    private final AllianceMemberRepository memberRepo;
    private final AllianceRepository allianceRepo;
    private final ViolationRecordRepository violationRepo;

    public AllianceService(AllianceMemberRepository memberRepo,
                          AllianceRepository allianceRepo,
                          ViolationRecordRepository violationRepo) {
        this.memberRepo = memberRepo;
        this.allianceRepo = allianceRepo;
        this.violationRepo = violationRepo;
    }

    /**
     * 检查农户所在联盟是否被冻结
     */
    public boolean isFarmerAllianceFrozen(Long farmerId) {
        Optional<AllianceMember> member = memberRepo.findByFarmerId(farmerId);
        if (member.isEmpty()) return false;
        Alliance alliance = allianceRepo.findById(member.get().getAllianceId()).orElse(null);
        if (alliance == null) return false;
        // 检查冻结是否已过期
        if (alliance.getIsFrozen() && alliance.getFrozenUntil() != null
                && alliance.getFrozenUntil().isBefore(LocalDateTime.now())) {
            // 自动解冻
            alliance.setIsFrozen(false);
            allianceRepo.save(alliance);
            return false;
        }
        return alliance.getIsFrozen();
    }

    /**
     * 上报违规 → 触发连坐（冻结联盟30天）
     */
    @Transactional
    public Map<String, Object> reportViolation(Long farmerId, String description, String severity) {
        AllianceMember member = memberRepo.findByFarmerId(farmerId)
                .orElseThrow(() -> new RuntimeException("农户不在任何联盟中"));

        // 记录违规
        ViolationRecord record = ViolationRecord.builder()
                .farmerId(farmerId)
                .description(description)
                .severity(severity != null ? severity : "MAJOR")
                .build();
        violationRepo.save(record);

        // 触发联盟冻结30天
        Alliance alliance = allianceRepo.findById(member.getAllianceId())
                .orElseThrow(() -> new RuntimeException("联盟不存在"));
        alliance.setIsFrozen(true);
        alliance.setFrozenUntil(LocalDateTime.now().plusDays(30));
        allianceRepo.save(alliance);

        Map<String, Object> resp = new HashMap<>();
        resp.put("message", "违规已记录，联盟已冻结30天");
        resp.put("allianceId", alliance.getId());
        resp.put("frozenUntil", alliance.getFrozenUntil());
        return resp;
    }

    /**
     * 合规农户绿色通道（连坐期间单独授信）
     */
    public boolean canBypassFreeze(Long farmerId) {
        Optional<AllianceMember> member = memberRepo.findByFarmerId(farmerId);
        return member.map(AllianceMember::getIsCleanCertified).orElse(false);
    }

    /**
     * 获取联盟成员列表
     */
    public List<AllianceMember> getMembers(Long allianceId) {
        return memberRepo.findByAllianceId(allianceId);
    }

    /**
     * 获取所有联盟（含冻结状态）
     */
    public List<Alliance> getAllAlliances() {
        return allianceRepo.findAll();
    }

    /**
     * 获取冻结中的联盟数量
     */
    public long getFrozenAllianceCount() {
        return allianceRepo.findByIsFrozen(true).size();
    }
}
