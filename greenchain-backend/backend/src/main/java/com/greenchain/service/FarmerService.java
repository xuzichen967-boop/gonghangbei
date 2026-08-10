package com.greenchain.service;

import com.greenchain.dto.*;
import java.util.List;

public interface FarmerService {
    FarmerDTO getById(Long id);
    List<FarmerDTO> listAll(Integer page, Integer size);
    void update(FarmerDTO dto);
    FarmerCreditAssessment assessCredit(Long farmerId);
}
