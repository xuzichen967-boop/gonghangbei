package com.greenchain.repository;

import com.greenchain.model.RiskAlert;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface RiskAlertRepository extends JpaRepository<RiskAlert, Long> {
    List<RiskAlert> findByIsHandledOrderByCreateTimeDesc(Boolean isHandled);
    List<RiskAlert> findTop10ByOrderByCreateTimeDesc();
}
