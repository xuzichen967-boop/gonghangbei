package com.greenchain.dto;

import lombok.Data;
import java.math.BigDecimal;

@Data
public class FarmerDTO {
    private Long id;
    private String name;
    private String phone;
    private String region;
    private String address;
    private BigDecimal plantingArea;
    private String fruitType;
    private BigDecimal annualSales;
    private Integer creditScore;
    private String geoCertification;
    private Integer cooperationYears;
    private Integer status;
}
