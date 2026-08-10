package com.greenchain.service;

import com.greenchain.model.RiskAlert;
import com.greenchain.repository.RiskAlertRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Map;

@Service
public class RiskAlertService {

    private final RiskAlertRepository alertRepo;

    public RiskAlertService(RiskAlertRepository alertRepo) {
        this.alertRepo = alertRepo;
    }

    @Transactional
    public RiskAlert pushAlert(Map<String, Object> payload) {
        RiskAlert alert = RiskAlert.builder()
                .keyword((String) payload.getOrDefault("keyword", ""))
                .sentiment((String) payload.getOrDefault("sentiment", "unknown"))
                .tags(payload.getOrDefault("tags", "").toString())
                .message((String) payload.getOrDefault("message", ""))
                .source((String) payload.getOrDefault("source", ""))
                .riskScore(payload.get("riskScore") != null
                        ? Double.parseDouble(payload.get("riskScore").toString()) : 0.0)
                .isHandled(false)
                .build();
        return alertRepo.save(alert);
    }

    public List<RiskAlert> getUnhandledAlerts() {
        return alertRepo.findByIsHandledOrderByCreateTimeDesc(false);
    }

    public List<RiskAlert> getRecentAlerts() {
        return alertRepo.findTop10ByOrderByCreateTimeDesc();
    }

    @Transactional
    public void markAsHandled(Long alertId) {
        RiskAlert alert = alertRepo.findById(alertId)
                .orElseThrow(() -> new RuntimeException("预警不存在"));
        alert.setIsHandled(true);
        alertRepo.save(alert);
    }
}
