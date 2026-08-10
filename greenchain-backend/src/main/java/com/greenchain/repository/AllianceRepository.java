package com.greenchain.repository;

import com.greenchain.model.Alliance;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface AllianceRepository extends JpaRepository<Alliance, Long> {
    List<Alliance> findByIsFrozen(Boolean isFrozen);
}
