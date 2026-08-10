package com.greenchain.enums;

public enum LoanProductType {
    COLD_CHAIN_LOAN(1, "绿色冷链专项贷"),
    EXPRESS_LOAN(2, "上市季极速周转贷"),
    GROUP_CREDIT(3, "品牌信用共同体"),
    COLD_CHAIN_INSURANCE(4, "冷链品质险");

    private final int code;
    private final String desc;

    LoanProductType(int code, String desc) {
        this.code = code;
        this.desc = desc;
    }

    public int getCode() { return code; }
    public String getDesc() { return desc; }
}
