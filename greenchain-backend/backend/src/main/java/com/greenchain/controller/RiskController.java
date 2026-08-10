package com.greenchain.controller;

import com.greenchain.dto.*;
import com.greenchain.service.RiskService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

@Tag(name = "风控接口", description = "银行风控数据查询")
@RestController
@RequestMapping("/risk")
public class RiskController {

    @Autowired
    private RiskService riskService;

    @Operation(summary = "获取农户风控评估报告")
    @GetMapping("/assessment/{farmerId}")
    public Result<RiskAssessmentDTO> assess(@PathVariable Long farmerId) {
        return Result.success(riskService.assess(farmerId));
    }
}
