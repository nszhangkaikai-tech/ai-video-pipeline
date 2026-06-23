---
name: ai-video-gen
description: >-
  AI 视频自动生成系统。9阶段管道：环境检测→调研→提案→脚本→分镜→素材→编辑→合成→预览→发布。
  支持口播教程、产品演示、知识讲解、动画解释器、纪录片、屏幕录制、电影风格7种类型。
  多平台发布配置（B站/抖音/YouTube/小红书）。
  API: aicopy.top (Grok 1.5 Fast)。安装后先检测环境，再读取模型/分辨率/时长。
  触发词：做视频、生成视频、AI视频、视频制作、视频创作、make video。
---

# AI 视频自动生成系统

## 9 阶段管道

```
环境检测 → 调研 → 提案 → 脚本 → 分镜 → 素材 → 编辑 → 合成 → 预览 → 发布
```

| 阶段 | 脚本 | 产出 | 审批 |
|------|------|------|------|
| 0 环境检测 | preflight.py + test_connection.py | 能力报告 | ❌ |
| 1 调研 | research.py | research_brief.json | ❌ |
| 2 提案 | proposal.py | proposal_packet.json | ✅ |
| 3 脚本 | generate_script.py | script.json | ✅ |
| 4 分镜 | generate_storyboard.py | scene_plan.json | ✅ |
| 5 素材 | generate_video.py | 视频片段 | ❌ |
| 6 编辑 | edit.py | edit_decisions.json | ❌ |
| 7 合成 | concat_videos.py | final.mp4 | ❌ |
| 7.5 预览 | preview.py | preview_report.json | ✅ |
| 8 发布 | publish.py | 多平台配置 | ✅ |

## 两种运行模式

### 批量模式（一键运行）

```bash
python3 ~/.hermes/skills/ai-video-gen/scripts/run_pipeline.py \
  --topic "主题" --type tutorial --duration 30 \
  --api-key "你的key"
```

加 `--skip-video` 跳过阶段5（仅测试管道流程）。

### 交互模式（逐步确认）

用户要求"提示词、文件、模型选择都要和我确认"时，必须用交互模式：
1. Agent 逐步执行每个阶段
2. 每步展示结果，等用户确认后再继续
3. 用户可修改提示词/旁白/场景时长/模型

流程：
```
阶段0: 环境检测 → 展示结果 → 用户确认
阶段1: 调研 → 展示调研内容 → 用户确认/修改
阶段2: 提案 → 展示概念方案 → 用户选择
阶段3: 脚本 → 展示旁白文案 → 用户确认/修改
阶段4: 分镜 → 展示每个场景的提示词+时长 → 用户确认/修改
阶段5: 模型选择 → 展示可用模型 → 用户选择
阶段6: 生成视频 → 执行
阶段7: 合成 → 展示最终视频
阶段7.5: 预览 → 展示检查结果 → 用户确认
阶段8: 发布 → 展示多平台配置 → 用户确认
```

**不要在交互模式中自动推进，必须等用户确认。**

## 视频类型

tutorial / product_demo / knowledge / animated_explainer / documentary / screen_demo / cinematic

## API 配置

config.yaml 在 skill 目录下。API Key 为 newapi session token，有时效性，失效返回 401。

## 依赖

- Python 3.10+
- ffmpeg（通过 imageio-ffmpeg 可用）
- aicopy.top API Key（需视频模型权限）

## Pitfalls

1. **API Key 时效**：session token 会过期，失效返回 401，需重新获取
2. **视频下载需 Referer**：CDN 必须带 `Referer: https://api.aicopy.top/`
3. **并发限制**：同时生成多场景可能超时，建议串行
4. **单片段时长**：最长 6-15 秒，长视频需拆分拼接
5. **模型限制**：Grok 1.5 Fast 仅 720p，1.5 Preview 仅首帧模式
6. **文件名匹配**：generate_video.py 输出 `scene_{id}_{timestamp}.mp4`，run_pipeline.py 用 glob `scene_*.mp4` 匹配
7. **SSL**：api.aicopy.top 需 verify=False / CERT_NONE
8. **模型路由**：`_get_api_type()` 中 `grok-imagine-video-1.5*` 必须路由到 `_create_grok()`，不能走 `_create_firefly()`（会拼接模型 ID 导致 model_not_found）
9. **API Key 传递**：run_pipeline.py 需通过 `--api-key` 传给 generate_video.py，否则阶段5失败
10. **config.yaml 读取**：yaml 模块可能未安装，需 try/except fallback 用简单字符串解析
11. **ffmpeg 路径**：通过 `imageio_ffmpeg.get_ffmpeg_exe()` 获取，不要硬编码路径
12. **修改前先计划**：用户要求"修改代码前制定简洁的实现计划"，不要直接改代码
13. **模型时长限制**：Grok 1.5 Fast 只支持 6s 或 10s，不支持 3s/4s/5s 等任意时长。分镜 duration 必须设为 6 或 10，否则 API 返回 `fail_to_fetch_task`
14. **分镜时长计算**：`max(6, ...)` 会导致短视频（<30s）场景过多。应根据总时长动态计算场景数：10s→2场景，20s→3场景，30s→5场景
