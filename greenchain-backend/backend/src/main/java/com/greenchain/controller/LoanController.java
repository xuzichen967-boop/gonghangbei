package com.greenchain.controller;

import com.greenchain.dto.*;
import com.greenchain.entity.LoanProduct;
import com.greenchain.service.LoanService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Tag(name = "贷款管理", description = "贷款产品查询、贷款申请、审批")
@RestController
@RequestMapping("/loan")
public class LoanController {

    @Autowired
    private LoanService loanService;

    @Operation(summary = "查询贷款产品列表")
    @GetMapping("/products")
    public Result<List<LoanProduct>> listProducts() {
        return Result.success(loanService.listProducts());
    }

    @Operation(summary = "提交贷款申请")
    @PostMapping("/apply")
    public Result<LoanApplicationDTO> apply(@Valid @RequestBody LoanApplicationRequest request) {
        return Result.success(loanService.apply(request));
    }

    @Operation(summary = "查询农户的贷款申请列表")
    @GetMapping("/my-applications/{farmerId}")
    public Result<List<LoanApplicationDTO>> listByFarmer(@PathVariable Long farmerId) {
        return Result.success(loanService.listByFarmer(farmerId));
    }

    @Operation(summary = "查询贷款申请详情")
    @GetMapping("/application/{id}")
    public Result<LoanApplicationDTO> getById(@PathVariable Long id) {
        return Result.success(loanService.getById(id));
    }

    @Operation(summary = "银行经理审批通过")
    @PostMapping("/approve/{id}")
    public Result<Void> approve(
            @PathVariable Long id,
            @RequestParam(required = false) Long reviewerId,
            @RequestParam(required = false) String reviewerName) {
        loanService.approve(id, reviewerId, reviewerName);
        return Result.success();
    }

    @Operation(summary = "银行经理审批拒绝")
    @PostMapping("/reject/{id}")
    public Result<Void> reject(
            @PathVariable Long id,
            @RequestParam(required = false) Long reviewerId,
            @RequestParam(required = false) String reviewerName,
            @RequestParam(required = false) String reason) {
        loanService.reject(id, reviewerId, reviewerName, reason);
        return Result.success();
    }
}
