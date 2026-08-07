package com.greenchain.repository;

import com.greenchain.model.LoanApplication;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;

public interface LoanApplicationRepository extends JpaRepository<LoanApplication, Long> {
    List<LoanApplication> findByFarmerId(Long farmerId);
    List<LoanApplication> findByStatus(String status);
    List<LoanApplication> findByFarmerIdAndStatus(Long farmerId, String status);

    @Query("SELECT l FROM LoanApplication l WHERE l.status = 'PENDING' ORDER BY l.createTime DESC")
    List<LoanApplication> findPendingOrderByTime();
}
