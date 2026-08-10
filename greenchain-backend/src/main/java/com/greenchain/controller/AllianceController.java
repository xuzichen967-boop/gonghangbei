package com.greenchain.controller;

import com.greenchain.model.Alliance;
import com.greenchain.model.AllianceMember;
import com.greenchain.service.AllianceService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/alliance")
public class AllianceController {

    private final AllianceService allianceService;

    public AllianceController(AllianceService allianceService) {
        this.allianceService = allianceService;
    }

    /**
     * 上报违规 → 触发连坐冻结
     */
    @PostMapping("/violation/{farmerId}")
    public ResponseEntity<?> reportViolation(@PathVariable Long farmerId,
                                              @RequestBody Map<String, String> body) {
        String desc = body.getOrDefault("description", "违规用药");
        String severity = body.getOrDefault("severity", "MAJOR");
        return ResponseEntity.ok(allianceService.reportViolation(farmerId, desc, severity));
    }

    /**
     * 获取联盟成员列表
     */
    @GetMapping("/members/{allianceId}")
    public ResponseEntity<?> getMembers(@PathVariable Long allianceId) {
        List<AllianceMember> members = allianceService.getMembers(allianceId);
        return ResponseEntity.ok(members);
    }

    /**
     * 获取所有联盟状态
     */
    @GetMapping("/list")
    public ResponseEntity<?> getAllAlliances() {
        List<Alliance> alliances = allianceService.getAllAlliances();
        long frozen = allianceService.getFrozenAllianceCount();
        return ResponseEntity.ok(Map.of(
                "alliances", alliances,
                "frozenCount", frozen,
                "totalCount", alliances.size()
        ));
    }

    /**
     * 检查农户是否有绿色通道资格
     */
    @GetMapping("/bypass/{farmerId}")
    public ResponseEntity<?> checkBypass(@PathVariable Long farmerId) {
        boolean canBypass = allianceService.canBypassFreeze(farmerId);
        return ResponseEntity.ok(Map.of("canBypass", canBypass));
    }
}
