package com.greenchain.service;

import com.greenchain.dto.*;
import com.greenchain.entity.LoanProduct;
import java.util.List;

public interface LoanService {
    List<LoanProduct> listProducts();
    LoanApplicationDTO apply(LoanApplicationRequest request);
    List<LoanApplicationDTO> listByFarmer(Long farmerId);
    LoanApplicationDTO getById(Long id);
    void approve(Long id, Long reviewerId, String reviewerName);
    void reject(Long id, Long reviewerId, String reviewerName, String reason);
}
