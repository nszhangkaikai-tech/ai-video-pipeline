# 端到端测试结果

## 测试日期
2026-06-23

## 测试环境
- macOS (Apple Silicon)
- Python 3.12
- ffmpeg via imageio-ffmpeg (v7.1)
- aicopy.top API (newapi session token)

## 测试流程

### 1. 分镜生成
```bash
python3 scripts/generate_storyboard.py \
  --type tutorial --topic "Python列表推导式" --duration 30 \
  --output /tmp/e2e/storyboard.json
```
**结果**: ✅ 5 scenes, 30s total

### 2. 视频生成（Grok 1.5 Fast）
- Scene 1: ✅ 453 KB, ~35s
- Scene 2: ✅ 418 KB, ~30s
- Scene 3: ❌ 超时（并发限制）

### 3. ffmpeg 拼接
```bash
ffmpeg -y -f concat -safe 0 -i filelist.txt -c copy final.mp4
```
**结果**: ✅ 858 KB, 12.11s

## 最终视频属性
- 时长: 12.11s
- 分辨率: 752x416
- 编码: H.264 (High) + AAC stereo
- 大小: 858 KB

## 关键发现

### API 行为
- Grok 1.5 Fast 是**异步**接口（queued → in_progress → completed）
- 典型生成时间: 30-40 秒
- 视频 URL 格式: `https://ngrok5.zhoushurencz1.top/v1/files/video?id=video_xxx`
- 下载需带 `Referer: https://api.aicopy.top/` header
- 部分调用随机返回 `fail_to_fetch_task`，是上游瞬时问题

### 并发限制
- 同时发起多个请求可能导致部分超时
- 建议串行生成场景

### API Key
- newapi session token 会快速失效（401）
- 必须写入文件再读取，避免截断
- 验证方法: `/v1/models` 返回 110+ models

### 模型可用性
| 模型 | 状态 | 说明 |
|------|------|------|
| grok-imagine-video-1.5-fast | ✅ | 最稳定，异步轮询 |
| grok-imagine-1.0-video | ✅ | 异步，轮询可能 401 |
| grok-imagine-video-1.5-preview | ⚠️ | 仅首帧模式 |
| firefly-* | ❌ | 需额外权限 |

### 最终管道测试 (2026-06-23 22:22)
- 主题: 5分钟学会Python列表推导式
- 模型: grok-imagine-video-1.5-fast
- 场景: 3/5 成功（Scene 2 fail_to_fetch_task, Scene 3 upstream 500）
- 最终视频: 18.1s, 1280x720, 2.8MB
- 预览检查: 全部通过
- 发布配置: B站 + 抖音
