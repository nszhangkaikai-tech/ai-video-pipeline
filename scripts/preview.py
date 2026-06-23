#!/usr/bin/env python3
"""
阶段7.5: 预览确认（Preview）
视频合成后，生成预览信息供用户确认，再发布。
"""
import argparse
import json
import os
import re
import subprocess
import sys


FFMPEG = "/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v7.1"


def get_video_info(video_path):
    """用 ffmpeg -i 获取视频信息"""
    info = {
        "exists": os.path.exists(video_path),
        "size_kb": 0,
        "duration": 0,
        "resolution": "",
        "codec": "",
    }

    if not info["exists"]:
        return info

    info["size_kb"] = os.path.getsize(video_path) / 1024

    # 用 ffmpeg -i 读取（不需要 ffprobe）
    try:
        result = subprocess.run(
            [FFMPEG, "-i", video_path],
            capture_output=True, text=True, timeout=10
        )
        # ffmpeg -i 输出到 stderr
        output = result.stderr

        # 解析时长: Duration: 00:00:12.11
        duration_match = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", output)
        if duration_match:
            h, m, s = duration_match.groups()
            info["duration"] = int(h) * 3600 + int(m) * 60 + float(s)

        # 解析分辨率: 752x416
        res_match = re.search(r"(\d{3,4})x(\d{3,4})", output)
        if res_match:
            info["resolution"] = f"{res_match.group(1)}x{res_match.group(2)}"

        # 解析编码: Video: h264
        codec_match = re.search(r"Video:\s*(\w+)", output)
        if codec_match:
            info["codec"] = codec_match.group(1)
    except:
        pass

    return info


def generate_preview(video_path, scene_plan_file=None, output_path=None):
    """生成预览确认"""
    video_info = get_video_info(video_path)

    # 读取分镜信息
    scenes = []
    if scene_plan_file and os.path.exists(scene_plan_file):
        with open(scene_plan_file) as f:
            scene_plan = json.load(f)
        scenes = scene_plan.get("scenes", [])

    preview = {
        "video_path": video_path,
        "video_info": video_info,
        "scenes_count": len(scenes),
        "scenes": [],
        "checks": [],
        "approved": False,
    }

    for scene in scenes:
        preview["scenes"].append({
            "id": scene.get("id"),
            "name": scene.get("name"),
            "duration": scene.get("duration"),
        })

    checks = preview["checks"]

    checks.append({"name": "文件存在", "passed": video_info["exists"],
                    "detail": video_path if video_info["exists"] else "不存在"})
    checks.append({"name": "文件大小", "passed": video_info["size_kb"] > 10,
                    "detail": f"{video_info['size_kb']:.0f} KB"})
    checks.append({"name": "视频时长", "passed": video_info["duration"] > 0,
                    "detail": f"{video_info['duration']:.1f}s" if video_info["duration"] > 0 else "未知"})
    checks.append({"name": "分辨率", "passed": bool(video_info["resolution"]),
                    "detail": video_info["resolution"] or "未知"})
    checks.append({"name": "场景完整性", "passed": len(scenes) > 0,
                    "detail": f"{len(scenes)} 个场景"})

    preview["all_passed"] = all(c["passed"] for c in checks)

    if output_path:
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(preview, f, indent=2, ensure_ascii=False)
        print(f"预览报告已保存: {output_path}")

    return preview


def main():
    parser = argparse.ArgumentParser(description="阶段7.5: 预览确认")
    parser.add_argument("--video", required=True, help="视频文件路径")
    parser.add_argument("--scene-plan", help="分镜文件路径")
    parser.add_argument("--output", help="输出文件路径")
    args = parser.parse_args()

    preview = generate_preview(args.video, args.scene_plan, args.output)

    info = preview["video_info"]
    print(f"\n{'=' * 50}")
    print(f"视频预览确认")
    print(f"{'=' * 50}")
    print(f"\n📹 视频: {preview['video_path']}")
    print(f"   大小: {info['size_kb']:.0f} KB | 时长: {info['duration']:.1f}s | {info['resolution']} | {info['codec']}")

    if preview["scenes"]:
        print(f"\n🎬 场景: ", end="")
        print(" → ".join(f"S{s['id']}({s['duration']}s)" for s in preview["scenes"]))

    print(f"\n✅ 检查:")
    for c in preview["checks"]:
        print(f"   {'✅' if c['passed'] else '❌'} {c['name']}: {c['detail']}")

    print(f"\n{'=' * 50}")
    print(f"{'✅ 全部通过，可以发布' if preview['all_passed'] else '⚠️ 有检查未通过'}")
    print(f"{'=' * 50}")

    if not args.output:
        print(json.dumps(preview, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
