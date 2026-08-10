package com.greenchain.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.greenchain.dto.FarmerCreditAssessment;
import com.greenchain.dto.FarmerDTO;
import com.greenchain.entity.CarbonAccount;
import com.greenchain.entity.Farmer;
import com.greenchain.mapper.CarbonAccountMapper;
import com.greenchain.mapper.FarmerMapper;
import com.greenchain.service.FarmerService;
import org.springframework.beans.BeanUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.List;

@Service
public class FarmerServiceImpl implements FarmerService {

    @Autowired
    private FarmerMapper farmerMapper;
    @Autowired
    private CarbonAccountMapper carbonAccountMapper;

    @Override
    public FarmerDTO getById(Long id) {
        Farmer farmer = farmerMapper.selectById(id);
        if (farmer == null) {
            throw new RuntimeException("农户不存在");
        }
        return toDTO(farmer);
    }

    @Override
    public List<FarmerDTO> listAll(Integer page, Integer size) {
        Page<Farmer> pageObj = new Page<>(page == null ? 1 : page, size == null ? 10 : size);
        Page<Farmer> result = farmerMapper.selectPage(pageObj,
            new LambdaQueryWrapper<Farmer>().orderByDesc(Farmer::getCreatedTime));
        List<FarmerDTO> list = new ArrayList<>();
        result.getRecords().forEach(f -> list.add(toDTO(f)));
        return list;
    }

    @Override
    public void update(FarmerDTO dto) {
        Farmer farmer = farmerMapper.selectById(dto.getId());
        if (farmer == null) {
            throw new RuntimeException("农户不存在");
        }
        if (dto.getPlantingArea() != null) farmer.setPlantingArea(dto.getPlantingArea());
        if (dto.getRegion() != null) farmer.setRegion(dto.getRegion());
        if (dto.getAddress() != null) farmer.setAddress(dto.getAddress());
        if (dto.getFruitType() != null) farmer.setFruitType(dto.getFruitType());
        if (dto.getAnnualSales() != null) farmer.setAnnualSales(dto.getAnnualSales());
        farmerMapper.updateById(farmer);
    }

    @Override
    public FarmerCreditAssessment assessCredit(Long farmerId) {
        Farmer farmer = farmerMapper.selectById(farmerId);
        if (farmer == null) {
            throw new RuntimeException("农户不存在");
        }

        FarmerCreditAssessment assessment = new FarmerCreditAssessment();
        assessment.setFarmerId(farmerId);
        assessment.setFarmerName(farmer.getName());

        // 信用评分计算模型
        int baseScore = 600;
        // 种植面积加分：每10亩加20分
        if (farmer.getPlantingArea() != null) {
            baseScore += farmer.getPlantingArea().divide(new BigDecimal("10"), 0, RoundingMode.DOWN).intValue() * 20;
        }
        // 年销售额加分
        if (farmer.getAnnualSales() != null) {
            if (farmer.getAnnualSales().compareTo(new BigDecimal("1000000")) > 0) baseScore += 80;
            else if (farmer.getAnnualSales().compareTo(new BigDecimal("500000")) > 0) baseScore += 50;
            else baseScore += 30;
        }
        // 合作年限加分
        if (farmer.getCooperationYears() != null) {
            baseScore += farmer.getCooperationYears() * 15;
        }
        // 地理标志认证加分
        if (farmer.getGeoCertification() != null && !farmer.getGeoCertification().isEmpty()) {
            baseScore += 50;
        }
        // 碳积分加分
        CarbonAccount account = carbonAccountMapper.selectOne(
            new LambdaQueryWrapper<CarbonAccount>().eq(CarbonAccount::getFarmerId, farmerId));
        if (account != null && account.getTotalPoints() != null) {
            if (account.getTotalPoints().compareTo(new BigDecimal("5000")) > 0) baseScore += 30;
            else if (account.getTotalPoints().compareTo(new BigDecimal("2000")) > 0) baseScore += 15;
        }

        int score = Math.min(baseScore, 1000);
        assessment.setCreditScore(score);

        // 评级
        if (score >= 850) { assessment.setCreditLevel("AAA"); assessment.setRiskLevel("极低"); }
        else if (score >= 750) { assessment.setCreditLevel("AA"); assessment.setRiskLevel("低"); }
        else if (score >= 650) { assessment.setCreditLevel("A"); assessment.setRiskLevel("中等"); }
        else if (score >= 550) { assessment.setCreditLevel("B"); assessment.setRiskLevel("较高"); }
        else { assessment.setCreditLevel("C"); assessment.setRiskLevel("高"); }

        // 推荐额度
        BigDecimal areaFactor = farmer.getPlantingArea() != null ? farmer.getPlantingArea() : BigDecimal.ONE;
        assessment.setRecommendedLimit(areaFactor.multiply(new BigDecimal("5000")).min(new BigDecimal("200000")));

        // 推荐利率
        if (score >= 750) assessment.setAnnualRate(new BigDecimal("3.8"));
        else if (score >= 650) assessment.setAnnualRate(new BigDecimal("4.5"));
        else assessment.setAnnualRate(new BigDecimal("5.5"));

        assessment.setSuggestion(score >= 650 ? "建议批准贷款申请" : "建议进一步审核或降低额度");

        // 更新农户信用分
        farmer.setCreditScore(score);
        farmerMapper.updateById(farmer);

        return assessment;
    }

    private FarmerDTO toDTO(Farmer farmer) {
        FarmerDTO dto = new FarmerDTO();
        BeanUtils.copyProperties(farmer, dto);
        return dto;
    }
}
