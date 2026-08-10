package com.greenchain.controller;

import com.greenchain.model.RiskAlert;
import com.greenchain.service.RiskAlertService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/alert")
public class AlertController {

    private final RiskAlertService alertService;

    public AlertController(RiskAlertService alertService) {
        this.alertService = alertService;
    }

    /**
     * 接收来自Python舆情监控脚本的预警推送
     */
    @PostMapping("/push")
    public ResponseEntity<?> pushAlert(@RequestBody Map<String, Object> payload) {
        RiskAlert alert = alertService.pushAlert(payload);
        return ResponseEntity.ok(Map.of(
                "message", "预警已接收",
                "alertId", alert.getId()
        ));
    }

    /**
     * 获取未处理的预警列表
     */
    @GetMapping("/unhandled")
    public ResponseEntity<?> getUnhandled() {
        List<RiskAlert> alerts = alertService.getUnhandledAlerts();
        return ResponseEntity.ok(alerts);
    }

    /**
     * 获取最近10条预警（银行端大屏用）
     */
    @GetMapping("/recent")
    public ResponseEntity<?> getRecent() {
        List<RiskAlert> alerts = alertService.getRecentAlerts();
        return ResponseEntity.ok(alerts);
    }

    /**
     * 标记预警为已处理
     */
    @PostMapping("/handle/{alertId}")
    public ResponseEntity<?> markHandled(@PathVariable Long alertId) {
        alertService.markAsHandled(alertId);
        return ResponseEntity.ok(Map.of("message", "已标记为处理"));
    }
}
