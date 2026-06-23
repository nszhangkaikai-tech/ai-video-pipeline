#!/usr/bin/env python3
"""
阶段2: 提案（Proposal）
基于调研，生成 2-3 个概念方案 + 成本估算。
"""
import argparse
import json
import os
import sys


# 概念模板
CONCEPT_TEMPLATES = {
    "tutorial": [
        {
            "name": "快速入门",
            "style": "口播教程",
            "duration": 30,
            "visual_approach": "屏幕录制+旁白解说",
            "scenes": 4,
            "estimated_cost": "$0.08",
            "tool_path": "grok-1.5-fast × 4 scenes",
        },
        {
            "name": "深度讲解",
            "style": "口播教程",
            "duration": 60,
            "visual_approach": "动画图解+代码演示",
            "scenes": 6,
            "estimated_cost": "$0.12",
            "tool_path": "grok-1.5-fast × 6 scenes",
        },
        {
            "name": "实战案例",
            "style": "屏幕录制",
            "duration": 45,
            "visual_approach": "真实操作录屏+注释",
            "scenes": 5,
            "estimated_cost": "$0.10",
            "tool_path": "grok-1.5-fast × 5 scenes",
        },
    ],
    "product_demo": [
        {
            "name": "产品概览",
            "style": "产品演示",
            "duration": 30,
            "visual_approach": "产品展示+功能标注",
            "scenes": 5,
            "estimated_cost": "$0.10",
            "tool_path": "grok-1.5-fast × 5 scenes",
        },
        {
            "name": "功能深挖",
            "style": "产品演示",
            "duration": 60,
            "visual_approach": "分功能演示+场景化",
            "scenes": 6,
            "estimated_cost": "$0.12",
            "tool_path": "grok-1.5-fast × 6 scenes",
        },
    ],
    "knowledge": [
        {
            "name": "概念解释",
            "style": "知识讲解",
            "duration": 45,
            "visual_approach": "动画图解+数据可视化",
            "scenes": 5,
            "estimated_cost": "$0.10",
            "tool_path": "grok-1.5-fast × 5 scenes",
        },
        {
            "name": "案例分析",
            "style": "知识讲解",
            "duration": 60,
            "visual_approach": "真实案例+图表分析",
            "scenes": 6,
            "estimated_cost": "$0.12",
            "tool_path": "grok-1.5-fast × 6 scenes",
        },
    ],
    "animated_explainer": [
        {
            "name": "科普短片",
            "style": "动画解释器",
            "duration": 60,
            "visual_approach": "MG动画+角色演绎",
            "scenes": 6,
            "estimated_cost": "$0.12",
            "tool_path": "grok-1.5-fast × 6 scenes",
        },
    ],
    "documentary": [
        {
            "name": "纪实风格",
            "style": "纪录片",
            "duration": 45,
            "visual_approach": "真实素材+旁白",
            "scenes": 5,
            "estimated_cost": "$0.10",
            "tool_path": "grok-1.5-fast × 5 scenes",
        },
    ],
    "screen_demo": [
        {
            "name": "操作教程",
            "style": "屏幕录制",
            "duration": 30,
            "visual_approach": "录屏+标注",
            "scenes": 4,
            "estimated_cost": "$0.08",
            "tool_path": "grok-1.5-fast × 4 scenes",
        },
    ],
    "cinematic": [
        {
            "name": "情绪短片",
            "style": "电影风格",
            "duration": 30,
            "visual_approach": "电影感镜头+配乐",
            "scenes": 4,
            "estimated_cost": "$0.08",
            "tool_path": "grok-1.5-fast × 4 scenes",
        },
    ],
}


def generate_proposal(research_file, video_type=None, output_path=None):
    """生成提案"""
    # 读取调研
    research = {}
    if research_file and os.path.exists(research_file):
        with open(research_file) as f:
            research = json.load(f)

    topic = research.get("topic", "未指定主题")

    # 如果未指定类型，根据调研推断
    if not video_type:
        video_type = "tutorial"  # 默认

    concepts = CONCEPT_TEMPLATES.get(video_type, CONCEPT_TEMPLATES["tutorial"])

    proposal = {
        "topic": topic,
        "video_type": video_type,
        "concepts": [],
        "selected_concept": None,
        "cost_estimate": {
            "video_generation": "$0.08",
            "tts": "$0.00",
            "total": "$0.08",
        },
    }

    for i, concept in enumerate(concepts, 1):
        proposal["concepts"].append({
            "id": i,
            **concept,
        })

    if output_path:
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(proposal, f, indent=2, ensure_ascii=False)
        print(f"提案已保存: {output_path}")

    return proposal


def main():
    parser = argparse.ArgumentParser(description="阶段2: 提案")
    parser.add_argument("--research", help="调研文件路径")
    parser.add_argument("--type", help="视频类型")
    parser.add_argument("--output", help="输出文件路径")
    args = parser.parse_args()

    proposal = generate_proposal(args.research, args.type, args.output)

    print(f"\n=== 提案: {proposal['topic']} ===\n")
    for c in proposal["concepts"]:
        print(f"概念 {c['id']}: {c['name']}")
        print(f"  风格: {c['style']}")
        print(f"  时长: {c['duration']}s")
        print(f"  视觉: {c['visual_approach']}")
        print(f"  场景: {c['scenes']}个")
        print(f"  预估: {c['estimated_cost']}")
        print()

    if not args.output:
        print(json.dumps(proposal, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
