#!/usr/bin/env python3
"""
视频拼接脚本
将多个视频片段拼接成一个完整视频，可选混入音频。

用法:
  python3 concat_videos.py \
    --input scene_01.mp4 scene_02.mp4 scene_03.mp4 \
    --output final.mp4 \
    --audio narration.mp3  # 可选
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def check_ffmpeg():
    """检查 ffmpeg 是否可用"""
    ffmpeg_path = "/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v7.1"
    if os.path.exists(ffmpeg_path):
        return True
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, timeout=5)
        return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def concat_videos(input_files, output_file, audio_file=None):
    """拼接视频文件"""
    if not check_ffmpeg():
        print("ERROR: ffmpeg 未安装。请安装: brew install ffmpeg")
        return False

    # 创建临时文件列表
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
        concat_list = f.name
        for video in input_files:
            f.write(f"file '{os.path.abspath(video)}'\n")

    try:
        # Step 1: 拼接视频
        cmd = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0",
            "-i", concat_list,
            "-c", "copy",
            output_file,
        ]
        print(f"  Concatenating {len(input_files)} videos...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"  ffmpeg concat error: {result.stderr[:300]}")
            return False

        # Step 2: 混入音频（如果有）
        if audio_file and os.path.exists(audio_file):
            temp_output = output_file + ".tmp.mp4"
            os.rename(output_file, temp_output)
            cmd = [
                "ffmpeg", "-y",
                "-i", temp_output,
                "-i", audio_file,
                "-c:v", "copy",
                "-c:a", "aac",
                "-map", "0:v:0",
                "-map", "1:a:0",
                "-shortest",
                output_file,
            ]
            print(f"  Mixing audio: {audio_file}")
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                print(f"  ffmpeg audio mix error: {result.stderr[:300]}")
                os.rename(temp_output, output_file)
            else:
                os.remove(temp_output)

        print(f"  Output: {output_file}")
        return True

    finally:
        os.unlink(concat_list)


def main():
    parser = argparse.ArgumentParser(description="视频拼接")
    parser.add_argument("--input", nargs="+", required=True, help="输入视频文件")
    parser.add_argument("--output", required=True, help="输出文件路径")
    parser.add_argument("--audio", help="音频文件（可选）")
    parser.add_argument("--list", help="从文件读取视频列表（每行一个路径）")
    args = parser.parse_args()

    input_files = args.input
    if args.list:
        with open(args.list) as f:
            input_files = [line.strip() for line in f if line.strip()]

    # 验证文件存在
    for video in input_files:
        if not os.path.exists(video):
            print(f"ERROR: 文件不存在: {video}")
            sys.exit(1)

    success = concat_videos(input_files, args.output, args.audio)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
