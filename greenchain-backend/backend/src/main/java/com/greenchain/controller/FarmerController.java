package com.greenchain.controller;

import com.greenchain.dto.*;
import com.greenchain.service.FarmerService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Tag(name = "农户管理", description = "农户信息CRUD、信用评估")
@RestController
@RequestMapping("/farmer")
public class FarmerController {

    @Autowired
    private FarmerService farmerService;

    @Operation(summary = "查询农户详情")
    @GetMapping("/{id}")
    public Result<FarmerDTO> getById(@PathVariable Long id) {
        return Result.success(farmerService.getById(id));
    }

    @Operation(summary = "农户列表")
    @GetMapping("/list")
    public Result<List<FarmerDTO>> list(
            @RequestParam(required = false) Integer page,
            @RequestParam(required = false) Integer size) {
        return Result.success(farmerService.listAll(page, size));
    }

    @Operation(summary = "更新农户信息")
    @PutMapping("/update")
    public Result<Void> update(@RequestBody FarmerDTO dto) {
        farmerService.update(dto);
        return Result.success();
    }

    @Operation(summary = "农户信用评估")
    @GetMapping("/{id}/credit-assess")
    public Result<FarmerCreditAssessment> assessCredit(@PathVariable Long id) {
        return Result.success(farmerService.assessCredit(id));
    }
}
