package com.greenchain.service;

import com.greenchain.dto.RiskAssessmentDTO;

public interface RiskService {
    RiskAssessmentDTO assess(Long farmerId);
}
