package com.greenchain.service;

import com.greenchain.dto.*;
import java.util.List;

public interface IotService {
    void receiveData(IotDataRequest request);
    List<IotDataDTO> getHistory(String deviceId, Integer page, Integer size);
    List<AlertRecordDTO> getAlerts(Long farmerId, Integer status);
    void handleAlert(Long alertId, String remark);
}
