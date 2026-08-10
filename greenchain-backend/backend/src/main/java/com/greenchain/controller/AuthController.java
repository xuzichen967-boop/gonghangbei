package com.greenchain.controller;

import com.greenchain.dto.*;
import com.greenchain.service.AuthService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

@Tag(name = "用户认证", description = "农户注册/登录、银行经理登录")
@RestController
@RequestMapping("/auth")
public class AuthController {

    @Autowired
    private AuthService authService;

    @Operation(summary = "发送短信验证码")
    @PostMapping("/sms/send")
    public Result<Void> sendSmsCode(@Valid @RequestBody SendSmsRequest request) {
        authService.sendSmsCode(request.getPhone());
        return Result.success();
    }

    @Operation(summary = "农户登录（手机号+验证码）")
    @PostMapping("/farmer/login")
    public Result<LoginResponse> farmerLogin(@Valid @RequestBody FarmerLoginRequest request) {
        return Result.success(authService.farmerLogin(request));
    }

    @Operation(summary = "农户注册")
    @PostMapping("/farmer/register")
    public Result<LoginResponse> farmerRegister(@Valid @RequestBody FarmerRegisterRequest request) {
        return Result.success(authService.farmerRegister(request));
    }

    @Operation(summary = "银行经理登录（手机号+密码）")
    @PostMapping("/bank/login")
    public Result<LoginResponse> bankLogin(@Valid @RequestBody BankLoginRequest request) {
        return Result.success(authService.bankLogin(request));
    }
}
