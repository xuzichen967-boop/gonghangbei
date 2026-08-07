package com.greenchain.controller;

import com.greenchain.config.JwtUtil;
import com.greenchain.dto.LoanApplyRequest;
import com.greenchain.dto.ReviewRequest;
import com.greenchain.model.LoanApplication;
import com.greenchain.service.AllianceService;
import com.greenchain.service.LoanService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/loan")
public class LoanController {

    private final LoanService loanService;
    private final AllianceService allianceService;
    private final JwtUtil jwtUtil;

    public LoanController(LoanService loanService, AllianceService allianceService, JwtUtil jwtUtil) {
        this.loanService = loanService;
        this.allianceService = allianceService;
        this.jwtUtil = jwtUtil;
    }

    /**
     * 农户提交贷款申请
     */
    @PostMapping("/apply")
    public ResponseEntity<?> apply(@RequestBody LoanApplyRequest req,
                                    @RequestHeader("Authorization") String token) {
        Long farmerId = jwtUtil.extractUserId(token.substring(7));
        // 检查联盟是否被冻结
        if (allianceService.isFarmerAllianceFrozen(farmerId)) {
            // 检查是否有绿色通道资格
            if (!allianceService.canBypassFreeze(farmerId)) {
                return ResponseEntity.status(403).body(Map.of("error", "所属品牌信用共同体已被冻结，暂无法申请"));
            }
        }
        LoanApplication app = loanService.createApplication(farmerId, req);
        return ResponseEntity.ok(app);
    }

    /**
     * 银行端审批
     */
    @PostMapping("/review/{appId}")
    public ResponseEntity<?> review(@PathVariable Long appId,
                                     @RequestBody ReviewRequest req,
                                     @RequestHeader("Authorization") String token) {
        String t = token.substring(7);
        if (!"BANK".equals(jwtUtil.extractRole(t))) {
            return ResponseEntity.status(403).body(Map.of("error", "无审批权限"));
        }
        Long reviewerId = jwtUtil.extractUserId(t);
        LoanApplication app = loanService.review(appId, req, reviewerId);
        return ResponseEntity.ok(app);
    }

    /**
     * 农户查看自己的贷款列表
     */
    @GetMapping("/my")
    public ResponseEntity<?> myLoans(@RequestHeader("Authorization") String token) {
        Long farmerId = jwtUtil.extractUserId(token.substring(7));
        List<LoanApplication> list = loanService.findByFarmerId(farmerId);
        return ResponseEntity.ok(list);
    }

    /**
     * 银行端获取待审批列表
     */
    @GetMapping("/pending")
    public ResponseEntity<?> getPending(@RequestHeader("Authorization") String token) {
        if (!"BANK".equals(jwtUtil.extractRole(token.substring(7)))) {
            return ResponseEntity.status(403).body(Map.of("error", "无权限"));
        }
        return ResponseEntity.ok(loanService.findPending());
    }

    /**
     * 检查联盟冻结状态
     */
    @GetMapping("/alliance/check")
    public ResponseEntity<?> checkAlliance(@RequestHeader("Authorization") String token) {
        Long farmerId = jwtUtil.extractUserId(token.substring(7));
        boolean frozen = allianceService.isFarmerAllianceFrozen(farmerId);
        boolean canBypass = allianceService.canBypassFreeze(farmerId);
        return ResponseEntity.ok(Map.of(
                "frozen", frozen,
                "canBypass", canBypass
        ));
    }
}
