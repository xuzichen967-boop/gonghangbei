package com.greenchain.controller;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.io.File;
import java.io.IOException;
import java.util.Map;
import java.util.UUID;

/**
 * 语音识别控制器
 * 接收小程序上传的音频文件，调用讯飞语音识别API返回文本
 * 讯飞开放平台文档：https://www.xfyun.cn/doc/asr/voicedictation/API.html
 */
@RestController
@RequestMapping("/api/asr")
public class AsrController {

    @Value("${xunfei.appid}")
    private String appId;

    @Value("${xunfei.apiKey}")
    private String apiKey;

    /**
     * 语音识别接口
     * 接收音频文件 → 保存临时文件 → 调用讯飞API → 返回识别文本
     */
    @PostMapping
    public ResponseEntity<?> recognize(@RequestParam("audio") MultipartFile audio) {
        try {
            // 1. 保存上传的音频到临时文件
            String tempDir = System.getProperty("java.io.tmpdir");
            String fileName = UUID.randomUUID().toString() + ".mp3";
            File tempFile = new File(tempDir + File.separator + fileName);
            audio.transferTo(tempFile);

            // 2. 调用讯飞语音识别API
            // 注意：讯飞WebAPI使用HTTP POST + Base64编码音频
            // 这里提供简化版实现，实际使用时需参考讯飞官方SDK
            String text = XunfeiAsrClient.recognize(tempFile, appId, apiKey);

            // 3. 清理临时文件
            tempFile.delete();

            return ResponseEntity.ok(Map.of("text", text));

        } catch (IOException e) {
            return ResponseEntity.status(500).body(Map.of("error", "音频处理失败：" + e.getMessage()));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", "语音识别失败：" + e.getMessage()));
        }
    }
}
