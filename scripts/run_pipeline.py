#!/usr/bin/env python3
"""
一键运行管道
串联 9 个阶段：调研→提案→脚本→分镜→素材→编辑→合成→预览→发布

用法:
  python3 run_pipeline.py \
    --topic "Python列表推导式" \
    --type tutorial \
    --duration 30 \
    --model grok-imagine-video-1.5-fast
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from datetime import datetime

SCRIPTS_DIR = Path(__file__).parent
FFMPEG = "/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v7.1"


def run_step(name, cmd):
    """运行一个阶段"""
    print(f"\n{'=' * 50}")
    print(f"📌 {name}")
    print(f"{'=' * 50}")
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=str(SCRIPTS_DIR))
    if result.stdout:
        print(result.stdout)
    if result.returncode != 0 and result.stderr:
        print(f"⚠️ {result.stderr[:200]}")
    return result.returncode == 0


def main():
    parser = argparse.ArgumentParser(description="AI 视频生成 - 一键管道")
    parser.add_argument("--topic", required=True, help="视频主题")
    parser.add_argument("--type", default="tutorial", help="视频类型")
    parser.add_argument("--duration", type=int, default=30, help="总时长(秒)")
    parser.add_argument("--model", default="grok-imagine-video-1.5-fast", help="视频模型")
    parser.add_argument("--resolution", default="720p", help="分辨率")
    parser.add_argument("--platforms", nargs="+", default=["bilibili", "douyin"], help="发布平台")
    parser.add_argument("--output-dir", help="输出目录")
    parser.add_argument("--api-key", help="API Key")
    parser.add_argument("--skip-video", action="store_true", help="跳过视频生成（仅测试管道）")
    args = parser.parse_args()

    # 创建项目目录
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    project_name = args.topic.replace(" ", "-")[:20]
    project_dir = Path(args.output_dir or f"/tmp/ai-video/{project_name}_{timestamp}")
    artifacts = project_dir / "artifacts"
    assets = project_dir / "assets" / "video"
    renders = project_dir / "renders"

    for d in [artifacts, assets, renders]:
        d.mkdir(parents=True, exist_ok=True)

    print(f"🎬 AI 视频生成管道")
    print(f"主题: {args.topic}")
    print(f"类型: {args.type}")
    print(f"时长: {args.duration}s")
    print(f"模型: {args.model}")
    print(f"输出: {project_dir}")

    # 阶段1: 调研
    run_step("阶段1: 调研", [
        sys.executable, str(SCRIPTS_DIR / "research.py"),
        "--topic", args.topic,
        "--output", str(artifacts / "research_brief.json")
    ])

    # 阶段2: 提案
    run_step("阶段2: 提案", [
        sys.executable, str(SCRIPTS_DIR / "proposal.py"),
        "--research", str(artifacts / "research_brief.json"),
        "--type", args.type,
        "--output", str(artifacts / "proposal_packet.json")
    ])

    # 阶段3: 脚本
    run_step("阶段3: 脚本", [
        sys.executable, str(SCRIPTS_DIR / "generate_script.py"),
        "--type", args.type,
        "--topic", args.topic,
        "--duration", str(args.duration),
        "--output", str(artifacts / "script.json")
    ])

    # 阶段4: 分镜
    run_step("阶段4: 分镜", [
        sys.executable, str(SCRIPTS_DIR / "generate_storyboard.py"),
        "--type", args.type,
        "--topic", args.topic,
        "--duration", str(args.duration),
        "--output", str(artifacts / "scene_plan.json")
    ])

    # 阶段5: 素材（可跳过）
    if not args.skip_video:
        cmd = [
            sys.executable, str(SCRIPTS_DIR / "generate_video.py"),
            "--storyboard", str(artifacts / "scene_plan.json"),
            "--model", args.model,
            "--resolution", args.resolution,
            "--output-dir", str(assets)
        ]
        if args.api_key:
            cmd.extend(["--api-key", args.api_key])
        run_step("阶段5: 素材生成", cmd)
    else:
        print(f"\n⏭️ 跳过阶段5: 素材生成")

    # 阶段6: 编辑
    run_step("阶段6: 编辑", [
        sys.executable, str(SCRIPTS_DIR / "edit.py"),
        "--scene-plan", str(artifacts / "scene_plan.json"),
        "--assets", str(assets),
        "--output", str(artifacts / "edit_decisions.json")
    ])

    # 阶段7: 合成
    scene_files = sorted(assets.glob("scene_*.mp4"))
    if scene_files:
        list_file = assets / "filelist.txt"
        with open(list_file, "w") as f:
            for sf in scene_files:
                f.write(f"file '{sf}'\n")

        final_video = renders / "final.mp4"
        run_step("阶段7: 合成", [
            FFMPEG, "-y", "-f", "concat", "-safe", "0",
            "-i", str(list_file), "-c", "copy", str(final_video)
        ])

        # 阶段7.5: 预览
        run_step("阶段7.5: 预览确认", [
            sys.executable, str(SCRIPTS_DIR / "preview.py"),
            "--video", str(final_video),
            "--scene-plan", str(artifacts / "scene_plan.json"),
            "--output", str(artifacts / "preview_report.json")
        ])

        # 阶段8: 发布
        run_step("阶段8: 发布", [
            sys.executable, str(SCRIPTS_DIR / "publish.py"),
            "--render", str(final_video),
            "--topic", args.topic,
            "--platforms"] + args.platforms + [
            "--output-dir", str(artifacts / "publish")
        ])
    else:
        print(f"\n⚠️ 无视频素材，跳过阶段7-8")

    # 汇总
    print(f"\n{'=' * 50}")
    print(f"✅ 管道完成")
    print(f"{'=' * 50}")
    print(f"项目目录: {project_dir}")
    print(f"产出文件:")
    for f in sorted(project_dir.rglob("*")):
        if f.is_file():
            print(f"  {f.relative_to(project_dir)}")


if __name__ == "__main__":
    main()
