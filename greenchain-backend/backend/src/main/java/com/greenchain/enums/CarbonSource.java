package com.greenchain.enums;

public enum CarbonSource {
    COLD_CHAIN("冷链运输"),
    ECO_PACKAGE("环保包装"),
    LOW_CARBON("低碳操作"),
    EXCHANGE("兑换消耗");

    private final String desc;

    CarbonSource(String desc) {
        this.desc = desc;
    }

    public String getDesc() { return desc; }
}
