package com.greenchain.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.greenchain.dto.*;
import com.greenchain.entity.*;
import com.greenchain.mapper.*;
import com.greenchain.service.LoanService;
import org.springframework.beans.BeanUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.atomic.AtomicLong;

@Service
public class LoanServiceImpl implements LoanService {

    @Autowired
    private LoanProductMapper loanProductMapper;
    @Autowired
    private LoanApplicationMapper loanApplicationMapper;
    @Autowired
    private FarmerMapper farmerMapper;
    @Autowired
    private CarbonAccountMapper carbonAccountMapper;

    private static final AtomicLong SEQ = new AtomicLong(1);

    private String generateNo() {
        return "LA" + LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyyMMddHHmmss"))
                + String.format("%04d", SEQ.getAndIncrement() % 10000);
    }

    @Override
    public List<LoanProduct> listProducts() {
        return loanProductMapper.selectList(
            new LambdaQueryWrapper<LoanProduct>().eq(LoanProduct::getStatus, 1)
        );
    }

    @Override
    @Transactional
    public LoanApplicationDTO apply(LoanApplicationRequest request) {
        // 校验农户
        Farmer farmer = farmerMapper.selectById(request.getFarmerId());
        if (farmer == null) throw new RuntimeException("农户不存在");

        // 校验产品
        LoanProduct product = loanProductMapper.selectById(request.getProductId());
        if (product == null || product.getStatus() != 1) throw new RuntimeException("产品不存在或已下架");

        // 校验金额
        if (request.getAmount().compareTo(product.getMaxAmount()) > 0)
            throw new RuntimeException("申请金额超过产品最高额度" + product.getMaxAmount() + "元");
        if (request.getAmount().compareTo(product.getMinAmount()) < 0)
            throw new RuntimeException("申请金额低于产品最低额度" + product.getMinAmount() + "元");

        // 校验期限
        if (request.getTerm() != null && product.getMinTerm() != null) {
            if (request.getTerm() < product.getMinTerm() || request.getTerm() > product.getMaxTerm())
                throw new RuntimeException("期限不在产品允许范围内");
        }

        // 模拟AI风险评估
        int riskScore = 100 - Math.min(farmer.getCreditScore() / 10, 100);
        String aiAssessment;
        if (riskScore <= 25) aiAssessment = "低风险客户，信用良好，建议批准";
        else if (riskScore <= 50) aiAssessment = "中等风险，经营稳定，可酌情批准";
        else aiAssessment = "风险较高，建议降低额度或要求额外担保";

        // 碳积分抵扣
        BigDecimal carbonDeduct = BigDecimal.ZERO;
        CarbonAccount carbonAccount = carbonAccountMapper.selectOne(
            new LambdaQueryWrapper<CarbonAccount>().eq(CarbonAccount::getFarmerId, request.getFarmerId()));
        if (carbonAccount != null && carbonAccount.getAvailablePoints().compareTo(new BigDecimal("100")) >= 0) {
            carbonDeduct = carbonAccount.getAvailablePoints().divide(new BigDecimal("100"), 2, RoundingMode.DOWN);
            carbonDeduct = carbonDeduct.min(new BigDecimal("50")); // 最多抵扣50元
        }

        LoanApplication app = new LoanApplication();
        app.setApplicationNo(generateNo());
        app.setFarmerId(request.getFarmerId());
        app.setProductId(request.getProductId());
        app.setAmount(request.getAmount());
        app.setTerm(request.getTerm());
        app.setAnnualRate(product.getAnnualRate());
        app.setPurpose(request.getPurpose());
        app.setStatus(0);
        app.setRiskScore(riskScore);
        app.setAiAssessment(aiAssessment);
        app.setCarbonCreditDeduct(carbonDeduct);
        loanApplicationMapper.insert(app);

        return toDTO(app, farmer, product);
    }

    @Override
    public List<LoanApplicationDTO> listByFarmer(Long farmerId) {
        List<LoanApplication> apps = loanApplicationMapper.selectList(
            new LambdaQueryWrapper<LoanApplication>()
                .eq(LoanApplication::getFarmerId, farmerId)
                .orderByDesc(LoanApplication::getCreatedTime));
        List<LoanApplicationDTO> result = new ArrayList<>();
        Farmer farmer = farmerMapper.selectById(farmerId);
        for (LoanApplication app : apps) {
            LoanProduct product = loanProductMapper.selectById(app.getProductId());
            result.add(toDTO(app, farmer, product));
        }
        return result;
    }

    @Override
    public LoanApplicationDTO getById(Long id) {
        LoanApplication app = loanApplicationMapper.selectById(id);
        if (app == null) throw new RuntimeException("申请记录不存在");
        Farmer farmer = farmerMapper.selectById(app.getFarmerId());
        LoanProduct product = loanProductMapper.selectById(app.getProductId());
        return toDTO(app, farmer, product);
    }

    @Override
    @Transactional
    public void approve(Long id, Long reviewerId, String reviewerName) {
        LoanApplication app = loanApplicationMapper.selectById(id);
        if (app == null) throw new RuntimeException("申请记录不存在");
        app.setStatus(2);
        app.setApproveTime(LocalDateTime.now());
        app.setReviewerId(reviewerId);
        app.setReviewerName(reviewerName);
        loanApplicationMapper.updateById(app);
    }

    @Override
    @Transactional
    public void reject(Long id, Long reviewerId, String reviewerName, String reason) {
        LoanApplication app = loanApplicationMapper.selectById(id);
        if (app == null) throw new RuntimeException("申请记录不存在");
        app.setStatus(3);
        app.setRejectReason(reason);
        app.setReviewerId(reviewerId);
        app.setReviewerName(reviewerName);
        loanApplicationMapper.updateById(app);
    }

    private LoanApplicationDTO toDTO(LoanApplication app, Farmer farmer, LoanProduct product) {
        LoanApplicationDTO dto = new LoanApplicationDTO();
        BeanUtils.copyProperties(app, dto);
        if (farmer != null) dto.setFarmerName(farmer.getName());
        if (product != null) {
            dto.setProductName(product.getProductName());
            dto.setProductType(product.getProductType());
            dto.setDailyRate(product.getDailyRate());
        }
        String[] statusDesc = {"待审核", "审核中", "已通过", "已拒绝", "已放款", "已结清"};
        dto.setStatusDesc(app.getStatus() < statusDesc.length ? statusDesc[app.getStatus()] : "未知");
        return dto;
    }
}
