package com.greenchain.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.greenchain.dto.RiskAssessmentDTO;
import com.greenchain.entity.*;
import com.greenchain.mapper.*;
import com.greenchain.service.RiskService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.math.RoundingMode;

@Service
public class RiskServiceImpl implements RiskService {

    @Autowired
    private FarmerMapper farmerMapper;
    @Autowired
    private CarbonAccountMapper carbonAccountMapper;
    @Autowired
    private IotSensorDataMapper iotSensorDataMapper;
    @Autowired
    private AlertRecordMapper alertRecordMapper;
    @Autowired
    private LoanApplicationMapper loanApplicationMapper;

    @Override
    public RiskAssessmentDTO assess(Long farmerId) {
        Farmer farmer = farmerMapper.selectById(farmerId);
        if (farmer == null) throw new RuntimeException("农户不存在");

        RiskAssessmentDTO dto = new RiskAssessmentDTO();
        dto.setFarmerId(farmerId);
        dto.setFarmerName(farmer.getName());

        // 1. 信用历史评分 (0-30分)
        int creditHistoryScore = 0;
        if (farmer.getCreditScore() != null) {
            creditHistoryScore = (int)(farmer.getCreditScore() * 0.3);
        }
        dto.setCreditHistory("信用评分" + farmer.getCreditScore() + "，历史表现" +
                (farmer.getCreditScore() >= 700 ? "良好" : "一般"));

        // 2. 经营状况评分 (0-25分)
        int operationScore = 0;
        if (farmer.getAnnualSales() != null && farmer.getPlantingArea() != null) {
            BigDecimal yieldPerArea = farmer.getAnnualSales().divide(
                farmer.getPlantingArea().max(BigDecimal.ONE), 0, RoundingMode.DOWN);
            if (yieldPerArea.compareTo(new BigDecimal("15000")) >= 0) operationScore = 25;
            else if (yieldPerArea.compareTo(new BigDecimal("10000")) >= 0) operationScore = 20;
            else operationScore = 15;
        }
        dto.setOperationStatus("亩产值" + (farmer.getAnnualSales() != null && farmer.getPlantingArea() != null ?
                farmer.getAnnualSales().divide(farmer.getPlantingArea().max(BigDecimal.ONE), 0, RoundingMode.DOWN) : "N/A") +
                "元/亩，经营" +
                (operationScore >= 20 ? "稳定" : "需关注"));

        // 3. IoT监控状态评分 (0-25分)
        int iotScore = 25; // 默认满分
        int abnormalCount = iotSensorDataMapper.selectCount(
            new LambdaQueryWrapper<IotSensorData>()
                .eq(IotSensorData::getFarmerId, farmerId)
                .eq(IotSensorData::getIsAbnormal, 1)
        ).intValue();
        if (abnormalCount > 5) iotScore = 10;
        else if (abnormalCount > 2) iotScore = 18;
        else if (abnormalCount > 0) iotScore = 22;
        dto.setIotMonitorStatus("异常记录" + abnormalCount + "次，" +
                (iotScore >= 20 ? "监控正常" : "存在异常需关注"));

        // 4. 碳积分状态评分 (0-20分)
        int carbonScore = 0;
        CarbonAccount account = carbonAccountMapper.selectOne(
            new LambdaQueryWrapper<CarbonAccount>().eq(CarbonAccount::getFarmerId, farmerId));
        if (account != null) {
            if (account.getTotalPoints().compareTo(new BigDecimal("5000")) >= 0) carbonScore = 20;
            else if (account.getTotalPoints().compareTo(new BigDecimal("2000")) >= 0) carbonScore = 15;
            else if (account.getTotalPoints().compareTo(new BigDecimal("1000")) >= 0) carbonScore = 10;
            else carbonScore = 5;
        }
        dto.setCarbonStatus("累计碳积分" + (account != null ? account.getTotalPoints() : 0) +
                "，" + (carbonScore >= 15 ? "绿色环保表现优秀" : "碳减排意识有待提升"));

        // 综合评分
        int totalScore = creditHistoryScore + operationScore + iotScore + carbonScore;
        dto.setOverallRiskScore(totalScore);

        // 风险等级 (分数越高风险越低)
        if (totalScore >= 80) { dto.setRiskLevel("极低风险"); }
        else if (totalScore >= 65) { dto.setRiskLevel("低风险"); }
        else if (totalScore >= 50) { dto.setRiskLevel("中等风险"); }
        else if (totalScore >= 35) { dto.setRiskLevel("较高风险"); }
        else { dto.setRiskLevel("高风险"); }

        // 推荐额度和利率
        BigDecimal baseLimit = BigDecimal.valueOf(farmer.getCreditScore()).multiply(new BigDecimal("200"));
        dto.setRecommendedLimit(baseLimit.min(new BigDecimal("200000")));

        if (totalScore >= 80) dto.setRecommendedRate(new BigDecimal("3.5"));
        else if (totalScore >= 65) dto.setRecommendedRate(new BigDecimal("4.0"));
        else if (totalScore >= 50) dto.setRecommendedRate(new BigDecimal("4.5"));
        else dto.setRecommendedRate(new BigDecimal("5.5"));

        // 建议
        if (totalScore >= 65) {
            dto.setSuggestion("该农户综合风险可控，建议批准贷款申请，推荐额度" +
                    dto.getRecommendedLimit() + "元，年化利率" + dto.getRecommendedRate() + "%");
        } else {
            dto.setSuggestion("该农户存在一定风险，建议降低贷款额度、增加担保措施或安排实地走访后再行审批");
        }

        return dto;
    }
}
