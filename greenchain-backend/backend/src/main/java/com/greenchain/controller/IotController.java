package com.greenchain.controller;

import com.greenchain.dto.*;
import com.greenchain.service.IotService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Tag(name = "IoT数据", description = "冷链传感器数据接收、告警管理")
@RestController
@RequestMapping("/iot")
public class IotController {

    @Autowired
    private IotService iotService;

    @Operation(summary = "接收传感器数据")
    @PostMapping("/data/receive")
    public Result<Void> receiveData(@Valid @RequestBody IotDataRequest request) {
        iotService.receiveData(request);
        return Result.success();
    }

    @Operation(summary = "查询传感器历史数据")
    @GetMapping("/data/history")
    public Result<List<IotDataDTO>> getHistory(
            @RequestParam(required = false) String deviceId,
            @RequestParam(required = false) Integer page,
            @RequestParam(required = false) Integer size) {
        return Result.success(iotService.getHistory(deviceId, page, size));
    }

    @Operation(summary = "查询告警列表")
    @GetMapping("/alerts")
    public Result<List<AlertRecordDTO>> getAlerts(
            @RequestParam(required = false) Long farmerId,
            @RequestParam(required = false) Integer status) {
        return Result.success(iotService.getAlerts(farmerId, status));
    }

    @Operation(summary = "处理告警")
    @PostMapping("/alerts/{id}/handle")
    public Result<Void> handleAlert(@PathVariable Long id, @RequestParam(required = false) String remark) {
        iotService.handleAlert(id, remark);
        return Result.success();
    }
}
