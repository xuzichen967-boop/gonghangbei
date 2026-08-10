package com.greenchain.repository;

import com.greenchain.model.AllianceMember;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;
import java.util.Optional;

public interface AllianceMemberRepository extends JpaRepository<AllianceMember, Long> {
    Optional<AllianceMember> findByFarmerId(Long farmerId);
    List<AllianceMember> findByAllianceId(Long allianceId);
    long countByAllianceId(Long allianceId);
}
