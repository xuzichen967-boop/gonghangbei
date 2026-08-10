package com.greenchain.service;

import com.greenchain.dto.*;
import java.util.List;

public interface CarbonService {
    CarbonAccountDTO getAccount(Long farmerId);
    List<CarbonCreditRecordDTO> getRecords(Long farmerId, Integer page, Integer size);
    CarbonAccountDTO exchangePoints(CarbonExchangeRequest request);
}
