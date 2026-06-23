#!/usr/bin/env python3
"""
提示词生成器
根据视频类型和主题，为每个场景生成详细的视频提示词。
"""
import argparse
import json
import os
import sys


# 提示词模板
PROMPT_TEMPLATES = {
    "tutorial": {
        "name": "口播教程",
        "style": "educational tutorial, clean background, professional presenter",
        "scenes": {
            "开场": "Title card animation with {topic}, clean modern design, text appearing with subtle animation, professional educational style, 16:9",
            "概念讲解": "Infographic-style visualization of {topic}, animated diagrams and charts, clean white background, educational motion graphics, step-by-step explanation",
            "操作演示": "Screen recording style demonstration of {topic}, code editor or terminal interface, cursor highlighting key areas, professional tutorial format",
            "总结回顾": "Summary card with key points about {topic}, bullet points appearing one by one, clean design, memory aid visualization",
            "结尾引导": "Outro screen with follow/subscribe animation, preview of next topic, professional ending, call to action"
        }
    },
    "product_demo": {
        "name": "产品演示",
        "style": "product showcase, modern sleek design, premium feel",
        "scenes": {
            "产品亮相": "Product reveal shot, dramatic lighting, clean background, brand logo animation, premium product photography style",
            "核心功能": "Feature demonstration of {topic}, UI screenshots with cursor interaction, highlight key features with annotations, modern tech aesthetic",
            "使用场景": "Real-world usage scenario of {topic}, lifestyle photography, people using the product, warm natural lighting",
            "对比优势": "Comparison infographic, side-by-side features, data visualization with charts, clean professional design",
            "行动号召": "Call to action screen, QR code or website display, limited time offer animation, urgency visual elements"
        }
    },
    "knowledge": {
        "name": "知识讲解",
        "style": "educational animation, infographic, data visualization",
        "scenes": {
            "问题引入": "Thought-provoking question about {topic}, dramatic opening, curiosity-driven hook, cinematic text reveal",
            "背景介绍": "Historical or contextual background of {topic}, timeline animation, map or diagram visualization, documentary style",
            "核心讲解": "Detailed explanation of {topic}, animated diagrams, flowcharts, step-by-step visual breakdown, educational motion graphics",
            "案例分析": "Real-world case study of {topic}, data charts and graphs, before/after comparison, evidence-based visualization",
            "总结升华": "Key takeaways summary, inspiring conclusion, call to deeper thinking, professional outro"
        }
    },
    "animated_explainer": {
        "name": "动画解释器",
        "style": "motion graphics, flat design, colorful engaging animation",
        "scenes": {
            "钩子": "Attention-grabbing opening hook about {topic}, dramatic visual, curiosity-inducing, cinematic reveal",
            "问题设定": "Problem statement about {topic}, relatable scenario, character or icon animation, engaging storytelling",
            "解释展开": "Step-by-step explanation of {topic}, animated icons and characters, flowing transitions, educational entertainment",
            "可视化示例": "Data visualization of {topic}, animated charts and graphs, infographic style, clear and colorful",
            "总结+行动": "Key points recap, call to action, inspiring ending, professional outro animation"
        }
    },
    "documentary": {
        "name": "纪录片",
        "style": "documentary, cinematic, natural lighting, real footage",
        "scenes": {
            "氛围建立": "Atmospheric establishing shot, wide angle, natural lighting, environmental context, cinematic composition",
            "主体展示": "Main subject presentation, detailed close-up, authentic moment, documentary storytelling",
            "细节特写": "Detail shots, macro photography, texture and form, artistic composition, visual poetry",
            "情感升华": "Emotional peak moment, dramatic lighting, powerful imagery, human connection",
            "余韵收尾": "Reflective ending, slow fade, lingering atmosphere, contemplative mood"
        }
    },
    "screen_demo": {
        "name": "屏幕录制",
        "style": "screen recording, tutorial, step-by-step demonstration",
        "scenes": {
            "介绍": "Introduction screen, topic overview, clean UI, professional setup",
            "操作演示": "Step-by-step screen recording, cursor highlights, zoom effects on key areas, clear narration markers",
            "结果展示": "Final result display, success confirmation, before/after comparison",
            "总结": "Summary recap, key steps highlighted, resources and links, professional outro"
        }
    },
    "cinematic": {
        "name": "电影风格",
        "style": "cinematic, dramatic, film grain, color grading",
        "scenes": {
            "开场": "Dramatic opening shot, atmospheric lighting, cinematic composition, mood-setting visuals",
            "冲突": "Tension building, dramatic conflict, dynamic camera movement, emotional intensity",
            "高潮": "Climactic moment, peak dramatic tension, powerful imagery, emotional release",
            "收尾": "Resolution and closure, lingering shot, emotional aftermath, memorable ending"
        }
    }
}


def generate_prompts(video_type, topic, aspect_ratio="16:9", output_path=None):
    """生成提示词"""
    template = PROMPT_TEMPLATES.get(video_type)
    if not template:
        print(f"ERROR: 未知视频类型: {video_type}")
        print(f"可用类型: {list(PROMPT_TEMPLATES.keys())}")
        sys.exit(1)

    prompts = []
    for scene_name, prompt_template in template["scenes"].items():
        prompt = prompt_template.format(topic=topic)
        prompts.append({
            "scene": scene_name,
            "prompt": f"{prompt}, {aspect_ratio}, high quality, professional video",
            "style": template["style"],
        })

    result = {
        "video_type": template["name"],
        "topic": topic,
        "aspect_ratio": aspect_ratio,
        "prompts": prompts,
    }

    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"提示词已保存: {output_path}")

    return result


def main():
    parser = argparse.ArgumentParser(description="生成视频提示词")
    parser.add_argument("--type", required=True,
                        choices=["tutorial", "product_demo", "knowledge", "animated_explainer",
                                 "documentary", "screen_demo", "cinematic"],
                        help="视频类型")
    parser.add_argument("--topic", required=True, help="视频主题")
    parser.add_argument("--aspect-ratio", default="16:9", help="宽高比")
    parser.add_argument("--output", help="输出文件路径")
    args = parser.parse_args()

    result = generate_prompts(args.type, args.topic, args.aspect_ratio, args.output)

    if not args.output:
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
