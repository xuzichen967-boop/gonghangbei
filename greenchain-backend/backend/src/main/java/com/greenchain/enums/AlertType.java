package com.greenchain.enums;

public enum AlertType {
    TEMP_HIGH("温度过高"),
    TEMP_LOW("温度过低"),
    HUMIDITY_HIGH("湿度过高"),
    POWER_OUT("断电告警");

    private final String desc;

    AlertType(String desc) {
        this.desc = desc;
    }

    public String getDesc() { return desc; }
}
