#!/usr/bin/env python3
"""
分镜脚本生成器
根据视频类型和主题，生成分镜 JSON。

用法:
  python3 generate_storyboard.py \
    --type tutorial \
    --topic "Python列表推导式" \
    --duration 60 \
    --output storyboard.json
"""
import argparse
import json
import os
import sys
from pathlib import Path


# 分镜模板
STORYBOARD_TEMPLATES = {
    "tutorial": {
        "name": "口播教程",
        "scenes": [
            {"name": "开场", "ratio": 0.10, "desc": "标题动画 + 主题引入"},
            {"name": "概念讲解", "ratio": 0.25, "desc": "核心概念可视化解释"},
            {"name": "操作演示", "ratio": 0.35, "desc": "分步操作演示"},
            {"name": "总结回顾", "ratio": 0.20, "desc": "要点回顾 + 记忆口诀"},
            {"name": "结尾引导", "ratio": 0.10, "desc": "关注引导 + 下期预告"},
        ],
    },
    "product_demo": {
        "name": "产品演示",
        "scenes": [
            {"name": "产品亮相", "ratio": 0.15, "desc": "产品外观 + 品牌 Logo"},
            {"name": "核心功能", "ratio": 0.30, "desc": "3 个核心功能展示"},
            {"name": "使用场景", "ratio": 0.25, "desc": "真实使用场景"},
            {"name": "对比优势", "ratio": 0.15, "desc": "数据/对比展示"},
            {"name": "行动号召", "ratio": 0.15, "desc": "购买引导 + 二维码"},
        ],
    },
    "knowledge": {
        "name": "知识讲解",
        "scenes": [
            {"name": "问题引入", "ratio": 0.10, "desc": "抛出问题/悬念"},
            {"name": "背景介绍", "ratio": 0.15, "desc": "相关背景铺垫"},
            {"name": "核心讲解", "ratio": 0.40, "desc": "主要知识点动画讲解"},
            {"name": "案例分析", "ratio": 0.20, "desc": "真实案例或数据"},
            {"name": "总结升华", "ratio": 0.15, "desc": "总结 + 延伸思考"},
        ],
    },
    "animated_explainer": {
        "name": "动画解释器",
        "scenes": [
            {"name": "钩子", "ratio": 0.08, "desc": "吸引注意力的开场"},
            {"name": "问题设定", "ratio": 0.12, "desc": "提出核心问题"},
            {"name": "解释展开", "ratio": 0.45, "desc": "逐步解释概念"},
            {"name": "可视化示例", "ratio": 0.20, "desc": "图表/动画示例"},
            {"name": "总结+行动", "ratio": 0.15, "desc": "总结要点+引导"},
        ],
    },
    "documentary": {
        "name": "纪录片蒙太奇",
        "scenes": [
            {"name": "氛围建立", "ratio": 0.15, "desc": "环境/场景建立"},
            {"name": "主体展示", "ratio": 0.35, "desc": "核心内容"},
            {"name": "细节特写", "ratio": 0.25, "desc": "细节/特写镜头"},
            {"name": "情感升华", "ratio": 0.15, "desc": "情感/主题升华"},
            {"name": "余韵收尾", "ratio": 0.10, "desc": "留白/余韵"},
        ],
    },
    "screen_demo": {
        "name": "屏幕录制演示",
        "scenes": [
            {"name": "介绍", "ratio": 0.10, "desc": "介绍要演示的内容"},
            {"name": "操作演示", "ratio": 0.60, "desc": "实际操作步骤"},
            {"name": "结果展示", "ratio": 0.15, "desc": "展示最终结果"},
            {"name": "总结", "ratio": 0.15, "desc": "要点总结"},
        ],
    },
    "cinematic": {
        "name": "电影风格",
        "scenes": [
            {"name": "开场", "ratio": 0.20, "desc": "氛围建立"},
            {"name": "冲突", "ratio": 0.30, "desc": "冲突/张力"},
            {"name": "高潮", "ratio": 0.30, "desc": "高潮/转折"},
            {"name": "收尾", "ratio": 0.20, "desc": "余韵/悬念"},
        ],
    },
}


def generate_storyboard(video_type, topic, total_duration=60,
                        aspect_ratio="16:9", output_path=None):
    """生成分镜 JSON"""
    template = STORYBOARD_TEMPLATES.get(video_type)
    if not template:
        print(f"ERROR: 未知视频类型: {video_type}")
        print(f"可用类型: {list(STORYBOARD_TEMPLATES.keys())}")
        sys.exit(1)

    scenes = []
    for i, scene_def in enumerate(template["scenes"], 1):
        duration = max(6, min(15, int(total_duration * scene_def["ratio"])))
        scenes.append({
            "id": i,
            "name": scene_def["name"],
            "duration": duration,
            "description": f"{topic} - {scene_def['desc']}",
            "visual_prompt": f"{topic}, {scene_def['desc']}, professional video, {aspect_ratio}",
            "narration": "",
            "transition": "fade",
        })

    storyboard = {
        "title": topic,
        "video_type": template["name"],
        "total_duration": total_duration,
        "aspect_ratio": aspect_ratio,
        "scenes": scenes,
        "created_at": __import__("datetime").datetime.now().isoformat(),
    }

    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(storyboard, f, indent=2, ensure_ascii=False)
        print(f"分镜已保存: {output_path}")

    return storyboard


def main():
    parser = argparse.ArgumentParser(description="生成分镜脚本")
    parser.add_argument("--type", required=True,
                        choices=["tutorial", "product_demo", "knowledge", "animated_explainer", "documentary", "screen_demo", "cinematic"],
                        help="视频类型")
    parser.add_argument("--topic", required=True, help="视频主题")
    parser.add_argument("--duration", type=int, default=60, help="总时长(秒)")
    parser.add_argument("--aspect-ratio", default="16:9", help="宽高比")
    parser.add_argument("--output", help="输出文件路径")
    args = parser.parse_args()

    storyboard = generate_storyboard(
        args.type, args.topic, args.duration,
        args.aspect_ratio, args.output,
    )

    if not args.output:
        print(json.dumps(storyboard, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
