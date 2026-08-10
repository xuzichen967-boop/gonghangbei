package com.greenchain.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.greenchain.dto.*;
import com.greenchain.entity.CarbonAccount;
import com.greenchain.entity.CarbonCredit;
import com.greenchain.mapper.CarbonAccountMapper;
import com.greenchain.mapper.CarbonCreditMapper;
import com.greenchain.service.CarbonService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.List;

@Service
public class CarbonServiceImpl implements CarbonService {

    @Autowired
    private CarbonAccountMapper carbonAccountMapper;
    @Autowired
    private CarbonCreditMapper carbonCreditMapper;

    @Override
    public CarbonAccountDTO getAccount(Long farmerId) {
        CarbonAccount account = carbonAccountMapper.selectOne(
            new LambdaQueryWrapper<CarbonAccount>().eq(CarbonAccount::getFarmerId, farmerId));
        if (account == null) {
            // 自动创建账户
            account = new CarbonAccount();
            account.setFarmerId(farmerId);
            account.setTotalPoints(BigDecimal.ZERO);
            account.setAvailablePoints(BigDecimal.ZERO);
            account.setUsedPoints(BigDecimal.ZERO);
            account.setLevel("BRONZE");
            carbonAccountMapper.insert(account);
        }
        return toDTO(account);
    }

    @Override
    public List<CarbonCreditRecordDTO> getRecords(Long farmerId, Integer page, Integer size) {
        Page<CarbonCredit> pageObj = new Page<>(page == null ? 1 : page, size == null ? 20 : size);
        Page<CarbonCredit> result = carbonCreditMapper.selectPage(pageObj,
            new LambdaQueryWrapper<CarbonCredit>()
                .eq(CarbonCredit::getFarmerId, farmerId)
                .orderByDesc(CarbonCredit::getCreatedTime));
        List<CarbonCreditRecordDTO> list = new ArrayList<>();
        result.getRecords().forEach(r -> list.add(toRecordDTO(r)));
        return list;
    }

    @Override
    @Transactional
    public CarbonAccountDTO exchangePoints(CarbonExchangeRequest request) {
        CarbonAccount account = carbonAccountMapper.selectOne(
            new LambdaQueryWrapper<CarbonAccount>().eq(CarbonAccount::getFarmerId, request.getFarmerId()));
        if (account == null) throw new RuntimeException("碳积分账户不存在");

        if (request.getPoints().compareTo(BigDecimal.ZERO) <= 0)
            throw new RuntimeException("兑换积分必须大于0");
        if (request.getPoints().compareTo(account.getAvailablePoints()) > 0)
            throw new RuntimeException("可用积分不足");
        if (request.getPoints().compareTo(new BigDecimal("100")) < 0)
            throw new RuntimeException("最低兑换100积分");

        // 100积分 = 1元
        BigDecimal deductAmount = request.getPoints().divide(new BigDecimal("100"), 2, RoundingMode.DOWN);

        // 更新账户
        account.setAvailablePoints(account.getAvailablePoints().subtract(request.getPoints()));
        account.setUsedPoints(account.getUsedPoints().add(request.getPoints()));
        carbonAccountMapper.updateById(account);

        // 记录兑换流水
        CarbonCredit credit = new CarbonCredit();
        credit.setFarmerId(request.getFarmerId());
        credit.setPoints(request.getPoints().negate());
        credit.setBalanceAfter(account.getAvailablePoints());
        credit.setSource("EXCHANGE");
        credit.setReferenceNo(request.getReferenceNo());
        credit.setDescription("碳积分兑换利息抵扣 " + deductAmount + "元");
        carbonCreditMapper.insert(credit);

        return toDTO(account);
    }

    private CarbonAccountDTO toDTO(CarbonAccount account) {
        CarbonAccountDTO dto = new CarbonAccountDTO();
        dto.setFarmerId(account.getFarmerId());
        dto.setTotalPoints(account.getTotalPoints());
        dto.setAvailablePoints(account.getAvailablePoints());
        dto.setUsedPoints(account.getUsedPoints());
        dto.setLevel(account.getLevel());
        dto.setInterestDeductAmount(account.getAvailablePoints()
            .divide(new BigDecimal("100"), 2, RoundingMode.DOWN));
        return dto;
    }

    private CarbonCreditRecordDTO toRecordDTO(CarbonCredit credit) {
        CarbonCreditRecordDTO dto = new CarbonCreditRecordDTO();
        dto.setId(credit.getId());
        dto.setFarmerId(credit.getFarmerId());
        dto.setPoints(credit.getPoints());
        dto.setBalanceAfter(credit.getBalanceAfter());
        dto.setSource(credit.getSource());
        dto.setReferenceNo(credit.getReferenceNo());
        dto.setDescription(credit.getDescription());
        dto.setCreatedTime(credit.getCreatedTime());
        // 来源描述
        switch (credit.getSource()) {
            case "COLD_CHAIN": dto.setSourceDesc("冷链运输"); break;
            case "ECO_PACKAGE": dto.setSourceDesc("环保包装"); break;
            case "LOW_CARBON": dto.setSourceDesc("低碳操作"); break;
            case "EXCHANGE": dto.setSourceDesc("兑换消耗"); break;
            default: dto.setSourceDesc(credit.getSource());
        }
        return dto;
    }
}
