package com.greenchain.repository;

import com.greenchain.model.ViolationRecord;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface ViolationRecordRepository extends JpaRepository<ViolationRecord, Long> {
    List<ViolationRecord> findByFarmerId(Long farmerId);
    long countByFarmerId(Long farmerId);
}
