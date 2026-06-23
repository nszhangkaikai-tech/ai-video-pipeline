# ai-video-pipeline

AI 视频自动生成系统 — 9 阶段管道

## 功能

- 🎬 7 种视频类型：口播教程、产品演示、知识讲解、动画解释器、纪录片、屏幕录制、电影风格
- 🔄 9 阶段管道：调研 → 提案 → 脚本 → 分镜 → 素材 → 编辑 → 合成 → 预览 → 发布
- 📱 多平台发布配置：B站、抖音、YouTube、小红书
- 🤖 支持 Grok 1.5 Fast 文生视频（6s/10s）
感谢https://api.aicopy.top/中转站赞助模型
## 安装

```bash
git clone https://github.com/yourusername/ai-video-pipeline.git
cd ai-video-pipeline
pip install pyyaml
```

## 配置

1. 复制配置文件：
```bash
cp config.example.yaml config.yaml
```

2. 编辑 `config.yaml`，填入你的 API Key：
```yaml
api:
  base_url: "https://api.aicopy.top"
  api_key: "your-api-key-here"
```

## 使用

### 一键生成（全自动）

```bash
python3 scripts/run_pipeline.py \
  --topic "你的主题" \
  --type tutorial \
  --duration 30 \
  --api-key "your-api-key"
```

### 交互式生成（逐步确认）

```bash
# 阶段0: 环境检测
python3 scripts/test_connection.py

# 阶段1: 调研
python3 scripts/research.py --topic "主题" --output research.json

# 阶段2: 提案
python3 scripts/proposal.py --research research.json --type tutorial --output proposal.json

# 阶段3: 脚本
python3 scripts/generate_script.py --type tutorial --topic "主题" --duration 30 --output script.json

# 阶段4: 分镜
python3 scripts/generate_storyboard.py --type tutorial --topic "主题" --duration 30 --output storyboard.json

# 阶段5: 素材
python3 scripts/generate_video.py --storyboard storyboard.json --api-key "your-key" --output-dir assets/

# 阶段6: 编辑
python3 scripts/edit.py --scene-plan storyboard.json --assets assets/ --output edit.json

# 阶段7: 合成
ffmpeg -f concat -safe 0 -i filelist.txt -c copy final.mp4

# 阶段7.5: 预览
python3 scripts/preview.py --video final.mp4 --scene-plan storyboard.json

# 阶段8: 发布
python3 scripts/publish.py --render final.mp4 --topic "主题" --output-dir publish/
```

## 目录结构

```
ai-video-pipeline/
├── SKILL.md                    # Hermes Skill 定义
├── README.md                   # 本文件
├── config.example.yaml         # 配置模板
├── .gitignore
├── references/
│   ├── models.json             # 视频模型配置
│   └── video-types.json        # 管道定义
└── scripts/
    ├── run_pipeline.py         # 一键管道
    ├── preflight.py            # 环境检测
    ├── test_connection.py      # API 连接测试
    ├── research.py             # 阶段1: 调研
    ├── proposal.py             # 阶段2: 提案
    ├── generate_script.py      # 阶段3: 脚本
    ├── generate_storyboard.py  # 阶段4: 分镜
    ├── generate_prompt.py      # 提示词生成
    ├── generate_video.py       # 阶段5: 素材
    ├── edit.py                 # 阶段6: 编辑
    ├── concat_videos.py        # 阶段7: 合成
    ├── preview.py              # 阶段7.5: 预览
    └── publish.py              # 阶段8: 发布
```

## 视频类型

| 类型 | 说明 | 场景数 |
|------|------|--------|
| tutorial | 口播教程 | 5 |
| product_demo | 产品演示 | 5 |
| knowledge | 知识讲解 | 5 |
| animated_explainer | 动画解释器 | 5 |
| documentary | 纪录片 | 5 |
| screen_demo | 屏幕录制 | 4 |
| cinematic | 电影风格 | 4 |

## 依赖

- Python 3.10+
- ffmpeg（视频拼接）
- pyyaml（配置读取）
- aicopy.top API Key（需视频模型权限）

## 许可证

MIT License
