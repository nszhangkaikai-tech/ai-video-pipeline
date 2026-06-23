#!/usr/bin/env python3
"""
阶段6: 编辑（Edit）
生成编辑决策：拼接顺序、转场、字幕、音频混合。
"""
import argparse
import json
import os
from pathlib import Path
import sys


def generate_edit_decisions(scene_plan_file, assets_dir, output_path=None):
    """生成编辑决策"""
    # 读取分镜
    scene_plan = {}
    if scene_plan_file and os.path.exists(scene_plan_file):
        with open(scene_plan_file) as f:
            scene_plan = json.load(f)

    scenes = scene_plan.get("scenes", [])

    # 构建时间线
    timeline = []
    current_time = 0

    for scene in scenes:
        duration = scene.get("duration", 6)
        scene_id = scene.get("id", len(timeline) + 1)

        # 检查视频文件是否存在
        video_path = str(Path(assets_dir) / f"scene_{scene_id:02d}.mp4")
        if not os.path.exists(video_path):
            video_path = f"assets/video/scene_{scene_id:02d}.mp4"

        timeline.append({
            "scene_id": scene_id,
            "name": scene.get("name", f"Scene {scene_id}"),
            "start": current_time,
            "end": current_time + duration,
            "duration": duration,
            "video_path": video_path,
            "transition": "fade" if scene_id > 1 else "cut",
            "narration": scene.get("narration", ""),
        })
        current_time += duration

    edit_decisions = {
        "total_duration": current_time,
        "timeline": timeline,
        "subtitles": {
            "enabled": True,
            "style": "default",
            "font_size": 24,
        },
        "audio_mix": {
            "narration": True,
            "music": False,
            "music_volume": 0.3,
        },
        "output_format": "mp4",
        "output_resolution": "1280x720",
    }

    if output_path:
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(edit_decisions, f, indent=2, ensure_ascii=False)
        print(f"编辑决策已保存: {output_path}")

    return edit_decisions


def main():
    parser = argparse.ArgumentParser(description="阶段6: 编辑")
    parser.add_argument("--scene-plan", help="分镜文件路径")
    parser.add_argument("--assets", help="素材目录")
    parser.add_argument("--output", help="输出文件路径")
    args = parser.parse_args()

    edit = generate_edit_decisions(args.scene_plan, args.assets, args.output)

    print(f"\n=== 编辑决策 ===\n")
    print(f"总时长: {edit['total_duration']}s")
    print(f"片段数: {len(edit['timeline'])}")
    print(f"字幕: {'开启' if edit['subtitles']['enabled'] else '关闭'}")
    print(f"\n时间线:")
    for t in edit["timeline"]:
        print(f"  [{t['start']:.1f}s - {t['end']:.1f}s] Scene {t['scene_id']}: {t['name']}")

    if not args.output:
        print(json.dumps(edit, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
