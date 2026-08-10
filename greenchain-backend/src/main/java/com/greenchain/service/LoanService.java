package com.greenchain.service;

import com.greenchain.dto.LoanApplyRequest;
import com.greenchain.dto.ReviewRequest;
import com.greenchain.model.LoanApplication;
import com.greenchain.repository.LoanApplicationRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.List;

@Service
public class LoanService {

    private final LoanApplicationRepository loanRepo;

    public LoanService(LoanApplicationRepository loanRepo) {
        this.loanRepo = loanRepo;
    }

    @Transactional
    public LoanApplication createApplication(Long farmerId, LoanApplyRequest req) {
        LoanApplication app = LoanApplication.builder()
                .farmerId(farmerId)
                .amount(req.getAmount())
                .termDays(req.getTermDays())
                .purpose(req.getPurpose())
                .voiceText(req.getVoiceText())
                .status("PENDING")
                .createTime(LocalDateTime.now())
                .build();
        return loanRepo.save(app);
    }

    @Transactional
    public LoanApplication review(Long appId, ReviewRequest req, Long reviewerId) {
        LoanApplication app = loanRepo.findById(appId)
                .orElseThrow(() -> new RuntimeException("申请不存在"));
        if (!"PENDING".equals(app.getStatus())) {
            throw new RuntimeException("该申请已处理");
        }
        if (req.getApproved()) {
            app.setStatus("APPROVED");
        } else {
            app.setStatus("REJECTED");
            app.setRejectReason(req.getRejectReason());
        }
        app.setReviewTime(LocalDateTime.now());
        app.setReviewedBy(reviewerId);
        return loanRepo.save(app);
    }

    public List<LoanApplication> findByFarmerId(Long farmerId) {
        return loanRepo.findByFarmerId(farmerId);
    }

    public List<LoanApplication> findPending() {
        return loanRepo.findByStatus("PENDING");
    }

    public List<LoanApplication> findByFarmerIdAndStatus(Long farmerId, String status) {
        return loanRepo.findByFarmerIdAndStatus(farmerId, status);
    }
}
