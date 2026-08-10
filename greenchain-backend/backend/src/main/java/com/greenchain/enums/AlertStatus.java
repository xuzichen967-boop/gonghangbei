package com.greenchain.enums;

public enum AlertStatus {
    UNHANDLED(0, "未处理"),
    CONFIRMED(1, "已确认"),
    RESOLVED(2, "已处理");

    private final int code;
    private final String desc;

    AlertStatus(int code, String desc) {
        this.code = code;
        this.desc = desc;
    }

    public int getCode() { return code; }
    public String getDesc() { return desc; }
}
