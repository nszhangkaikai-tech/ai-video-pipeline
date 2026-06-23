# aicopy.top API 踩坑记录

## Grok 1.5 Fast 时长限制

模型只支持 6s 或 10s，不支持任意时长。

```json
// ❌ 错误：3s 会报错
{"model": "grok-imagine-video-1.5-fast", "video_length": 3, ...}
// Error: Model only supports video_length 6 or 10 seconds

// ✅ 正确：用 6s 或 10s
{"model": "grok-imagine-video-1.5-fast", "video_length": 6, ...}
```

## API Key 类型

key 是 newapi session token，不是永久 key。特点：
- 有时效性，用几次后会失效
- 失效后返回 HTTP 401 "Invalid token"
- 不同分组有不同模型权限（"视频分组1.2X" 有视频模型，"default" 没有）
- 需要定期更换

## 模型路由

`_get_api_type()` 中的路由逻辑：
- `grok-imagine-video-1.5*` → `grok_preview` → 必须用 `_create_grok()`
- `grok-imagine-1.0*` → `grok` → 用 `_create_grok()`
- `firefly-*` → `openai` → 用 `_create_firefly()`

如果 `grok_preview` 走了 `_create_firefly()`，模型 ID 会被拼接成 `grok-imagine-video-1.5-fast-6s-16x9-720p`，导致 `model_not_found`。

## 视频下载

CDN 地址必须带 `Referer: https://api.aicopy.top/`，否则 403。

```python
req.add_header("Referer", "https://api.aicopy.top/")
req.add_header("User-Agent", "Mozilla/5.0")
```

## ffmpeg concat 格式

文件列表必须用 `file 'path'` 格式，不能只写路径：

```
# ❌ 错误
/tmp/video/scene_01.mp4

# ✅ 正确
file '/tmp/video/scene_01.mp4'
```
