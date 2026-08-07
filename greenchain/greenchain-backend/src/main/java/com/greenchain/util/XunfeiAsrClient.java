package com.greenchain.util;

import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.util.Base64;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Instant;
import java.util.HashMap;
import java.util.Map;
import org.json.JSONObject;

/**
 * 讯飞语音识别客户端（简化版）
 * 完整文档：https://www.xfyun.cn/doc/asr/voicedictation/API.html
 *
 * 实际生产环境建议使用讯飞提供的 Java SDK
 * 此处为演示用的最小实现
 */
public class XunfeiAsrClient {

    /**
     * 调用讯飞语音识别API
     * @param audioFile 音频文件
     * @param appId 讯飞应用ID
     * @param apiKey 讯飞API Key
     * @return 识别出的文本
     */
    public static String recognize(File audioFile, String appId, String apiKey) throws IOException, InterruptedException {
        // 1. 读取音频文件并Base64编码
        byte[] audioBytes = readFileToBytes(audioFile);
        String audioBase64 = Base64.getEncoder().encodeToString(audioBytes);

        // 2. 构造请求参数
        JSONObject param = new JSONObject();
        param.put("engine_type", "sms16k"); // 16k采样率
        param.put("aue", "raw");

        JSONObject payload = new JSONObject();
        payload.put("audio", audioBase64);

        JSONObject requestBody = new JSONObject();
        requestBody.put("common", new JSONObject().put("app_id", appId));
        requestBody.put("business", param);
        requestBody.put("data", payload);

        // 3. 发送HTTP请求（讯飞WebAPI地址）
        // 注意：实际地址和鉴权方式请参考讯飞最新文档
        String url = "https://api.xfyun.cn/v1/service/v1/iat";
        HttpClient client = HttpClient.newHttpClient();
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(url))
                .header("Content-Type", "application/json")
                .header("X-Appid", appId)
                .header("X-CurTime", String.valueOf(Instant.now().getEpochSecond()))
                .header("X-Param", Base64.getEncoder().encodeToString(param.toString().getBytes()))
                .header("X-CheckSum", generateChecksum(apiKey, audioBase64))
                .POST(HttpRequest.BodyPublishers.ofString(requestBody.toString()))
                .build();

        HttpResponse<String> response = client.send(request, HttpResponse.BodyHandlers.ofString());
        JSONObject respJson = new JSONObject(response.body());

        // 4. 解析返回结果
        if (respJson.getInt("code") == 0) {
            return respJson.getJSONObject("data").getString("result");
        } else {
            throw new RuntimeException("讯飞API错误：" + respJson.getString("message"));
        }
    }

    private static byte[] readFileToBytes(File file) throws IOException {
        try (FileInputStream fis = new FileInputStream(file)) {
            byte[] data = new byte[(int) file.length()];
            fis.read(data);
            return data;
        }
    }

    private static String generateChecksum(String apiKey, String audioBase64) {
        // 讯飞鉴权：MD5(apiKey + curTime + paramBase64)
        // 简化实现，实际请使用 MessageDigest
        return Integer.toHexString((apiKey + audioBase64).hashCode());
    }
}
