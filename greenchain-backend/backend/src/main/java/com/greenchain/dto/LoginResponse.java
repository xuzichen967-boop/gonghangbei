package com.greenchain.dto;

import lombok.Data;

@Data
public class LoginResponse {
    private String token;
    private Long userId;
    private String name;
    private Integer userType;
    private String role;
}
