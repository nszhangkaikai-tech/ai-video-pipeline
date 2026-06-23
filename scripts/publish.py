#!/usr/bin/env python3
"""
阶段8: 发布（Publish）
生成多平台发布配置：B站/抖音/YouTube/小红书。
"""
import argparse
import json
import os
import sys


# 平台配置
PLATFORMS = {
    "bilibili": {
        "name": "B站",
        "title_max": 80,
        "desc_max": 2000,
        "tags_max": 10,
        "aspect_ratio": "16:9",
        "resolution": "1920x1080",
        "tag_prefix": "#",
        "style": "技术向、教程向",
    },
    "douyin": {
        "name": "抖音",
        "title_max": 55,
        "desc_max": 500,
        "tags_max": 5,
        "aspect_ratio": "9:16",
        "resolution": "1080x1920",
        "tag_prefix": "#",
        "style": "短平快、吸引眼球",
    },
    "youtube": {
        "name": "YouTube",
        "title_max": 100,
        "desc_max": 5000,
        "tags_max": 15,
        "aspect_ratio": "16:9",
        "resolution": "1920x1080",
        "tag_prefix": "",
        "style": "English, SEO-friendly",
    },
    "xiaohongshu": {
        "name": "小红书",
        "title_max": 20,
        "desc_max": 1000,
        "tags_max": 10,
        "aspect_ratio": "3:4",
        "resolution": "1080x1440",
        "tag_prefix": "#",
        "style": "图文感、干货分享",
    },
}


def generate_multi_platform(render_file, topic, platforms=None, output_dir=None):
    """生成多平台发布配置"""
    if platforms is None:
        platforms = list(PLATFORMS.keys())

    results = {}

    for platform in platforms:
        config = PLATFORMS.get(platform)
        if not config:
            continue

        # 生成标题
        if platform == "youtube":
            title = f"How to Use {topic} - Complete Tutorial"
        elif platform == "xiaohongshu":
            title = f"{topic}教程"
        else:
            title = f"{topic}：完整教程"

        if len(title) > config["title_max"]:
            title = title[:config["title_max"] - 3] + "..."

        # 生成描述
        if platform == "youtube":
            description = f"Learn {topic} in this complete tutorial.\n\n"
            description += "In this video:\n"
            description += f"1. What is {topic}\n"
            description += f"2. How to use {topic}\n"
            description += f"3. Best practices\n\n"
            description += f"#{topic.replace(' ', '')} #Tutorial #Programming"
        elif platform == "xiaohongshu":
            description = f"📚 {topic}教程\n\n"
            description += f"✨ 3个核心要点：\n"
            description += f"1. 基础概念\n"
            description += f"2. 实际用法\n"
            description += f"3. 最佳实践\n\n"
            description += f"#教程 #{topic.replace(' ', '')} #干货分享"
        elif platform == "douyin":
            description = f"{topic}教程，3分钟学会！"
        else:
            description = f"本视频详细讲解了{topic}的核心概念和实际应用。\n\n"
            description += "要点：\n"
            description += f"1. {topic}的基本概念\n"
            description += f"2. {topic}的实际用法\n"
            description += f"3. {topic}的最佳实践\n\n"
            description += f"#教程 #{topic.replace(' ', '')} #编程"

        if len(description) > config["desc_max"]:
            description = description[:config["desc_max"] - 3] + "..."

        # 生成标签
        base_tags = [topic, "教程"]
        if platform == "youtube":
            tags = base_tags + ["programming", "tutorial", "coding", "python"]
        elif platform == "douyin":
            tags = base_tags + ["编程", "Python"]
        elif platform == "xiaohongshu":
            tags = base_tags + ["编程学习", "Python", "技术干货"]
        else:
            tags = base_tags + ["编程", "Python", "学习"]

        publish_config = {
            "platform": platform,
            "platform_name": config["name"],
            "title": title,
            "description": description,
            "tags": tags[:config["tags_max"]],
            "aspect_ratio": config["aspect_ratio"],
            "resolution": config["resolution"],
            "render_file": render_file,
            "style_guide": config["style"],
            "thumbnail": {
                "style": "default",
                "text": topic,
                "aspect_ratio": config["aspect_ratio"],
            },
        }

        results[platform] = publish_config

        # 保存到文件
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            path = os.path.join(output_dir, f"publish_{platform}.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(publish_config, f, indent=2, ensure_ascii=False)

    # 保存汇总
    if output_dir:
        summary_path = os.path.join(output_dir, "publish_all.json")
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)

    return results


def main():
    parser = argparse.ArgumentParser(description="阶段8: 发布（多平台）")
    parser.add_argument("--render", required=True, help="视频文件路径")
    parser.add_argument("--topic", required=True, help="视频主题")
    parser.add_argument("--platforms", nargs="+",
                        choices=["bilibili", "douyin", "youtube", "xiaohongshu"],
                        default=["bilibili", "douyin", "youtube", "xiaohongshu"],
                        help="发布平台列表")
    parser.add_argument("--output-dir", help="输出目录")
    args = parser.parse_args()

    results = generate_multi_platform(args.render, args.topic, args.platforms, args.output_dir)

    # 打印所有平台配置
    for platform, config in results.items():
        print(f"\n{'=' * 50}")
        print(f"平台: {config['platform_name']}")
        print(f"{'=' * 50}")
        print(f"标题: {config['title']}")
        print(f"标签: {', '.join(config['tags'])}")
        print(f"比例: {config['aspect_ratio']}")
        print(f"分辨率: {config['resolution']}")
        print(f"风格: {config['style_guide']}")
        print(f"\n描述:\n{config['description']}")

    if not args.output_dir:
        print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
