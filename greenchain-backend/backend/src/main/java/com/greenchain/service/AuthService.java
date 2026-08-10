package com.greenchain.service;

import com.greenchain.dto.*;

public interface AuthService {
    void sendSmsCode(String phone);
    LoginResponse farmerLogin(FarmerLoginRequest request);
    LoginResponse farmerRegister(FarmerRegisterRequest request);
    LoginResponse bankLogin(BankLoginRequest request);
}
