package com.greenchain.enums;

public enum LoanStatus {
    PENDING(0, "待审核"),
    REVIEWING(1, "审核中"),
    APPROVED(2, "已通过"),
    REJECTED(3, "已拒绝"),
    DISBURSED(4, "已放款"),
    SETTLED(5, "已结清");

    private final int code;
    private final String desc;

    LoanStatus(int code, String desc) {
        this.code = code;
        this.desc = desc;
    }

    public int getCode() { return code; }
    public String getDesc() { return desc; }
}
