# aicopy.top 视频 API 验证记录

## 验证日期
2026-06-23

## API Key 行为

### Session Token 时效性
- API key 是 session token，非永久 key
- 用几次后会返回 `401: Invalid token`
- 模型列表端点 (`/v1/models`) 可能仍然工作，但视频生成端点失效
- **解决方案**：定期刷新 key，或使用支持永久 key 的 provider

### 分组权限
- 视频模型在"视频分组1.2X"，与图片模型分组不同
- 部分 key 只有图片权限（返回 `model_not_found`）
- 110 个模型中，95 个是视频模型

## 已验证的视频模型

### Grok 1.5 Fast ✅ 推荐
```json
{
  "model": "grok-imagine-video-1.5-fast",
  "endpoint": "/v1/videos",
  "method": "POST",
  "sync": true,
  "resolutions": ["720p"],
  "max_duration": 6
}
```

**调用格式：**
```python
{
    "model": "grok-imagine-video-1.5-fast",
    "prompt": "视频提示词",
    "duration": 6,
    "video_length": 6,
    "aspect_ratio": "16:9",
    "resolution": "HD",
    "video_config": {
        "video_length": 6,
        "aspect_ratio": "16:9",
        "resolution": "HD",
        "preset": "normal"
    }
}
```

**响应格式：**
```json
{
    "id": "task_xxx",
    "url": "https://ngrok5.zhoushurencz1.top/v1/files/video?id=video_xxx",
    "status": "completed",
    "model": "grok-imagine-video-1.5-fast",
    "prompt": "...",
    "size": "1280x720"
}
```

### Grok 1.0 ✅
- 异步任务，需轮询 `/v1/videos/{task_id}`
- 支持 480p/720p

### Grok 1.5 Preview ⚠️ 仅首帧模式
- 不支持文生视频，必须提供首帧图片
- 错误：`requires an input image (text-to-video is not supported)`

### Firefly 系列 ❌ 权限不足
- firefly-sora2, firefly-veo31, firefly-kling3, firefly-runway45
- 通过 `/v1/chat/completions` 端点调用

## 视频下载

CDN 地址：`https://ngrok5.zhoushurencz1.top/v1/files/video?id=video_xxx`

**必须带 Header：**
- `Referer: https://api.aicopy.top/`
- `User-Agent: Mozilla/5.0`

## 错误处理

| 错误 | 原因 | 解决 |
|------|------|------|
| 401 Unauthorized | key 失效 | 刷新 key |
| model_not_found | 权限不足 | 检查分组 |
| SSL 错误 | 证书验证失败 | verify=False |

## 性能参考

| 模型 | 生成时间 | 文件大小 |
|------|----------|----------|
| Grok 1.5 Fast | 30-60s | 2-3 MB |
| Grok 1.0 | 60-120s | 2-3 MB |
