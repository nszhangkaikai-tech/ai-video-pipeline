#!/usr/bin/env python3
"""
剧本生成器
根据提示词和时长，生成结构化剧本。
"""
import argparse
import json
import os
import sys


# 场景结构定义
SCENE_STRUCTURES = {
    "tutorial": [
        {"name": "开场", "ratio": 0.10, "desc": "标题动画+主题引入", "narration_template": "今天教你{topic}"},
        {"name": "概念讲解", "ratio": 0.25, "desc": "核心概念解释", "narration_template": "{topic}的核心概念是..."},
        {"name": "操作演示", "ratio": 0.35, "desc": "分步操作演示", "narration_template": "让我们一步步来看..."},
        {"name": "总结回顾", "ratio": 0.20, "desc": "要点回顾+记忆口诀", "narration_template": "记住这三个要点..."},
        {"name": "结尾引导", "ratio": 0.10, "desc": "关注引导+下期预告", "narration_template": "如果觉得有用，点个关注..."},
    ],
    "product_demo": [
        {"name": "产品亮相", "ratio": 0.15, "desc": "产品外观+品牌展示", "narration_template": "隆重介绍..."},
        {"name": "核心功能", "ratio": 0.30, "desc": "主要功能演示", "narration_template": "它有三大核心功能..."},
        {"name": "使用场景", "ratio": 0.25, "desc": "实际使用场景", "narration_template": "在实际使用中..."},
        {"name": "对比优势", "ratio": 0.15, "desc": "数据/对比展示", "narration_template": "相比竞品..."},
        {"name": "行动号召", "ratio": 0.15, "desc": "购买引导", "narration_template": "现在就来试试..."},
    ],
    "knowledge": [
        {"name": "问题引入", "ratio": 0.10, "desc": "提出问题或悬念", "narration_template": "你有没有想过..."},
        {"name": "背景介绍", "ratio": 0.15, "desc": "相关背景知识", "narration_template": "要理解这个，先看背景..."},
        {"name": "核心讲解", "ratio": 0.40, "desc": "主要知识点讲解", "narration_template": "关键在于..."},
        {"name": "案例分析", "ratio": 0.20, "desc": "实际案例或数据", "narration_template": "举个例子..."},
        {"name": "总结升华", "ratio": 0.15, "desc": "总结+延伸思考", "narration_template": "总结一下..."},
    ],
    "animated_explainer": [
        {"name": "钩子", "ratio": 0.08, "desc": "吸引注意力的开场", "narration_template": "你知道吗..."},
        {"name": "问题设定", "ratio": 0.12, "desc": "提出核心问题", "narration_template": "问题是..."},
        {"name": "解释展开", "ratio": 0.45, "desc": "逐步解释概念", "narration_template": "简单来说..."},
        {"name": "可视化示例", "ratio": 0.20, "desc": "图表/动画示例", "narration_template": "看这个图..."},
        {"name": "总结+行动", "ratio": 0.15, "desc": "总结要点+引导", "narration_template": "所以..."},
    ],
    "documentary": [
        {"name": "氛围建立", "ratio": 0.15, "desc": "环境/场景建立", "narration_template": ""},
        {"name": "主体展示", "ratio": 0.35, "desc": "核心内容", "narration_template": ""},
        {"name": "细节特写", "ratio": 0.25, "desc": "细节/特写镜头", "narration_template": ""},
        {"name": "情感升华", "ratio": 0.15, "desc": "情感/主题升华", "narration_template": ""},
        {"name": "余韵收尾", "ratio": 0.10, "desc": "留白/余韵", "narration_template": ""},
    ],
    "screen_demo": [
        {"name": "介绍", "ratio": 0.10, "desc": "介绍要演示的内容", "narration_template": "今天演示..."},
        {"name": "操作演示", "ratio": 0.60, "desc": "实际操作步骤", "narration_template": "首先...然后..."},
        {"name": "结果展示", "ratio": 0.15, "desc": "展示最终结果", "narration_template": "这就是最终效果..."},
        {"name": "总结", "ratio": 0.15, "desc": "要点总结", "narration_template": "总结一下步骤..."},
    ],
    "cinematic": [
        {"name": "开场", "ratio": 0.20, "desc": "氛围建立", "narration_template": ""},
        {"name": "冲突", "ratio": 0.30, "desc": "冲突/张力", "narration_template": ""},
        {"name": "高潮", "ratio": 0.30, "desc": "高潮/转折", "narration_template": ""},
        {"name": "收尾", "ratio": 0.20, "desc": "余韵/悬念", "narration_template": ""},
    ],
}


def generate_script(video_type, topic, total_duration=30, prompts_file=None, output_path=None):
    """生成剧本"""
    structure = SCENE_STRUCTURES.get(video_type)
    if not structure:
        print(f"ERROR: 未知视频类型: {video_type}")
        sys.exit(1)

    # 加载提示词（如果有）
    prompts_map = {}
    if prompts_file and os.path.exists(prompts_file):
        with open(prompts_file) as f:
            prompts_data = json.load(f)
        for p in prompts_data.get("prompts", []):
            prompts_map[p["scene"]] = p["prompt"]

    sections = []
    for i, scene_def in enumerate(structure, 1):
        duration = max(6, int(total_duration * scene_def["ratio"]))
        narration = scene_def["narration_template"].format(topic=topic)
        visual_prompt = prompts_map.get(scene_def["name"], f"{topic} - {scene_def['desc']}, professional video")

        sections.append({
            "id": i,
            "name": scene_def["name"],
            "duration": duration,
            "description": f"{topic} - {scene_def['desc']}",
            "narration": narration,
            "visual_prompt": visual_prompt,
            "enhancement_cue": f"Visual: {scene_def['desc']}; Audio: narration",
        })

    script = {
        "title": topic,
        "video_type": video_type,
        "total_duration": total_duration,
        "sections": sections,
    }

    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(script, f, indent=2, ensure_ascii=False)
        print(f"剧本已保存: {output_path}")

    return script


def main():
    parser = argparse.ArgumentParser(description="生成剧本")
    parser.add_argument("--type", required=True,
                        choices=["tutorial", "product_demo", "knowledge", "animated_explainer",
                                 "documentary", "screen_demo", "cinematic"],
                        help="视频类型")
    parser.add_argument("--topic", required=True, help="视频主题")
    parser.add_argument("--duration", type=int, default=30, help="总时长(秒)")
    parser.add_argument("--prompts", help="提示词文件路径")
    parser.add_argument("--output", help="输出文件路径")
    args = parser.parse_args()

    script = generate_script(args.type, args.topic, args.duration, args.prompts, args.output)

    if not args.output:
        print(json.dumps(script, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
