#!/usr/bin/env python3
"""
阶段1: 调研（Research）
调研主题，收集资料，了解受众和竞品。
"""
import argparse
import json
import os
import sys


def generate_research(topic, output_path=None):
    """生成调研简报"""
    research = {
        "topic": topic,
        "audience": "",
        "angles": [],
        "data_points": [],
        "competitors": [],
        "sources": [],
        "key_questions": [],
    }

    # 基础框架（Agent 会填充具体内容）
    print(f"=== 调研: {topic} ===")
    print(f"\n请提供以下信息（或让 Agent 自动调研）:")
    print(f"1. 目标受众是谁？")
    print(f"2. 有哪些切入角度？")
    print(f"3. 有哪些关键数据点？")
    print(f"4. 竞品/参考视频有哪些？")
    print(f"5. 信息来源？")

    if output_path:
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(research, f, indent=2, ensure_ascii=False)
        print(f"\n调研简报已保存: {output_path}")
        print(f"（待填充具体内容）")

    return research


def main():
    parser = argparse.ArgumentParser(description="阶段1: 调研")
    parser.add_argument("--topic", required=True, help="视频主题")
    parser.add_argument("--output", help="输出文件路径")
    args = parser.parse_args()

    research = generate_research(args.topic, args.output)

    if not args.output:
        print(json.dumps(research, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
