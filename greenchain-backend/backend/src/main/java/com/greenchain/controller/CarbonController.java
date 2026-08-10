package com.greenchain.controller;

import com.greenchain.dto.*;
import com.greenchain.service.CarbonService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Tag(name = "碳积分管理", description = "积分查询、兑换")
@RestController
@RequestMapping("/carbon")
public class CarbonController {

    @Autowired
    private CarbonService carbonService;

    @Operation(summary = "查询碳积分账户")
    @GetMapping("/account/{farmerId}")
    public Result<CarbonAccountDTO> getAccount(@PathVariable Long farmerId) {
        return Result.success(carbonService.getAccount(farmerId));
    }

    @Operation(summary = "查询积分记录")
    @GetMapping("/records/{farmerId}")
    public Result<List<CarbonCreditRecordDTO>> getRecords(
            @PathVariable Long farmerId,
            @RequestParam(required = false) Integer page,
            @RequestParam(required = false) Integer size) {
        return Result.success(carbonService.getRecords(farmerId, page, size));
    }

    @Operation(summary = "碳积分兑换利息抵扣")
    @PostMapping("/exchange")
    public Result<CarbonAccountDTO> exchange(@Valid @RequestBody CarbonExchangeRequest request) {
        return Result.success(carbonService.exchangePoints(request));
    }
}
