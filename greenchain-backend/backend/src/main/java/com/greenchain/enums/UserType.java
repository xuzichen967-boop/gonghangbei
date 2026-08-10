package com.greenchain.enums;

public enum UserType {
    FARMER(1, "农户"),
    BANK_MANAGER(2, "银行经理");

    private final int code;
    private final String desc;

    UserType(int code, String desc) {
        this.code = code;
        this.desc = desc;
    }

    public int getCode() { return code; }
    public String getDesc() { return desc; }
}
