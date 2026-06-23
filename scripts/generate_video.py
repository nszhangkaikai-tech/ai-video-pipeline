#!/usr/bin/env python3
"""
AI 视频生成脚本
根据分镜 JSON 调用 aicopy.top API 生成视频片段，最终拼接成完整视频。

用法:
  python3 generate_video.py \
    --storyboard storyboard.json \
    --model sora-v3-fast \
    --resolution 720p \
    --aspect-ratio 16:9 \
    --output-dir ~/Videos/ai-generated/
"""
import argparse
import json
import os
import ssl
import sys
import time
import urllib.request
import urllib.error
from pathlib import Path
from datetime import datetime


# ============================================================
# API Client
# ============================================================

class VideoAPI:
    """aicopy.top 视频生成 API 客户端"""

    def __init__(self, api_key, base_url="https://api.aicopy.top", timeout=900):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.ctx = ssl.create_default_context()
        self.ctx.check_hostname = False
        self.ctx.verify_mode = ssl.CERT_NONE

    def _request(self, endpoint, payload=None, method="GET"):
        headers = {"Authorization": f"Bearer {self.api_key}"}
        data = None
        if payload:
            headers["Content-Type"] = "application/json"
            data = json.dumps(payload).encode()

        req = urllib.request.Request(
            f"{self.base_url}{endpoint}",
            data=data, headers=headers, method=method,
        )
        try:
            resp = urllib.request.urlopen(req, context=self.ctx, timeout=self.timeout)
            return json.loads(resp.read())
        except urllib.error.HTTPError as e:
            body = e.read().decode()
            try:
                return json.loads(body)
            except:
                raise Exception(f"HTTP {e.code}: {body[:500]}")

    def create_video(self, model, prompt, duration=6, aspect_ratio="16:9",
                     resolution="720p", reference_images=None):
        """创建视频生成任务"""
        api_type = self._get_api_type(model)

        if api_type == "sora_v3":
            return self._create_sora_v3(model, prompt, duration, aspect_ratio,
                                        resolution, reference_images)
        elif api_type in ("grok", "grok_preview"):
            return self._create_grok(model, prompt, duration, aspect_ratio,
                                     resolution, reference_images)
        elif api_type == "openai":
            return self._create_firefly(model, prompt, duration, aspect_ratio,
                                        resolution, reference_images)
        else:
            raise ValueError(f"Unknown api_type: {api_type}")

    def _get_api_type(self, model):
        """根据模型 ID 判断 API 类型"""
        if "sora-v3" in model:
            return "sora_v3"
        elif model.startswith("grok-imagine-1.0"):
            return "grok"
        elif model.startswith("grok-imagine-video-1.5"):
            return "grok_preview"
        elif any(k in model for k in ["firefly", "kling", "veo", "runway"]):
            return "openai"
        elif "grok" in model:
            return "grok"
        return "unknown"

    def _create_sora_v3(self, model, prompt, duration, aspect_ratio,
                        resolution, reference_images):
        size_map = {"16:9": "1280x720", "9:16": "720x1280", "1:1": "1024x1024"}
        payload = {
            "model": model,
            "prompt": prompt,
            "duration": duration,
            "seconds": str(duration),
            "size": size_map.get(aspect_ratio, "1280x720"),
            "video_config": {
                "aspect_ratio": aspect_ratio,
                "resolution_name": resolution,
                "reference_mode": "auto",
            },
        }
        if reference_images:
            payload["reference_images"] = reference_images
            payload["video_config"]["reference_mode"] = "start_frame"

        return self._request("/v1/videos", payload, method="POST")

    def _create_grok(self, model, prompt, duration, aspect_ratio,
                     resolution, reference_images):
        res_map = {"720p": "HD", "1080p": "HD", "480p": "SD"}
        payload = {
            "model": model,
            "prompt": prompt,
            "duration": duration,
            "video_length": duration,
            "aspect_ratio": aspect_ratio,
            "resolution": res_map.get(resolution, "SD"),
            "video_config": {
                "video_length": duration,
                "aspect_ratio": aspect_ratio,
                "resolution": res_map.get(resolution, "SD"),
                "preset": "normal",
            },
        }
        if reference_images:
            payload["reference_images"] = reference_images

        return self._request("/v1/videos", payload, method="POST")

    def _create_firefly(self, model, prompt, duration, aspect_ratio,
                        resolution, reference_images):
        ar_clean = aspect_ratio.replace(":", "x")
        model_id = f"{model}-{duration}s-{ar_clean}-{resolution}"
        messages = [{"role": "user", "content": prompt}]

        if reference_images:
            content = []
            for img in reference_images[:3]:
                content.append({
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{img}"},
                })
            content.append({"type": "text", "text": prompt})
            messages = [{"role": "user", "content": content}]

        payload = {
            "model": model_id,
            "messages": messages,
            "stream": False,
            "aspect_ratio": aspect_ratio,
            "video_length": duration,
            "resolution": resolution,
        }
        return self._request("/v1/chat/completions", payload, method="POST")

    def poll_task(self, task_id, interval=5, max_attempts=120):
        """轮询任务状态直到完成"""
        for i in range(max_attempts):
            time.sleep(interval)
            result = self._request(f"/v1/videos/{task_id}")

            status = (result.get("status") or result.get("state") or
                      result.get("task_status") or result.get("job_status") or
                      "unknown")

            # 检查嵌套状态
            if "data" in result and isinstance(result["data"], dict):
                status = result["data"].get("status", status)

            print(f"  [Poll {i+1}/{max_attempts}] status={status}")

            if status in ("success", "completed", "generated"):
                video_url = self._extract_video_url(result)
                return {"status": "success", "video_url": video_url, "raw": result}
            elif status in ("failed", "error"):
                error = result.get("error", "Unknown error")
                return {"status": "failed", "error": error, "raw": result}

        return {"status": "timeout", "error": "Max poll attempts reached"}

    def _extract_video_url(self, result):
        """从响应中提取视频 URL"""
        fields = [
            "video_url", "result_url", "url",
            "video.url", "data.video_url", "data.result_url", "data.url",
        ]
        obj = result
        for field in fields:
            parts = field.split(".")
            val = obj
            for p in parts:
                if isinstance(val, dict):
                    val = val.get(p)
                else:
                    val = None
                    break
            if val and isinstance(val, str) and val.startswith("http"):
                return val
        return None

    def download_video(self, url, output_path):
        """下载视频文件"""
        req = urllib.request.Request(url)
        req.add_header("User-Agent", "Mozilla/5.0")
        req.add_header("Referer", f"{self.base_url}/")
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with urllib.request.urlopen(req, context=ctx, timeout=120) as resp:
            with open(output_path, "wb") as f:
                f.write(resp.read())
        return output_path


# ============================================================
# TTS (文本转语音)
# ============================================================

def generate_tts(api_key, text, output_path, voice="zhichu",
                 base_url="https://api.aicopy.top"):
    """调用百炼 TTS 或 aicopy.top 生成语音"""
    # Placeholder: 使用 bl speech synthesize 或其他 TTS API
    # 实际实现需要接入 TTS 服务
    print(f"  [TTS] Skipping (no TTS API configured): {text[:50]}...")
    return None


# ============================================================
# Main
# ============================================================

def main():
    parser = argparse.ArgumentParser(description="AI 视频生成")
    parser.add_argument("--storyboard", required=True, help="分镜 JSON 文件路径")
    parser.add_argument("--model", default="grok-imagine-video-1.5-fast", help="视频模型")
    parser.add_argument("--resolution", default="720p", help="分辨率")
    parser.add_argument("--aspect-ratio", default="16:9", help="宽高比")
    parser.add_argument("--output-dir", default="./output", help="输出目录")
    parser.add_argument("--api-key", help="API Key (或从环境变量 AICOPY_API_KEY 读取)")
    parser.add_argument("--base-url", default="https://api.aicopy.top", help="API 基地址")
    parser.add_argument("--with-tts", action="store_true", help="生成 TTS 旁白")
    args = parser.parse_args()

    # API Key: args > env > config.yaml
    api_key = args.api_key or os.environ.get("AICOPY_API_KEY", "")
    if not api_key:
        # 尝试从配置文件读取
        config_path = os.path.expanduser("~/.hermes/skills/ai-video-gen/config.yaml")
        if os.path.exists(config_path):
            try:
                import yaml
                with open(config_path) as f:
                    config = yaml.safe_load(f)
                    api_key = config.get("api", {}).get("api_key", "")
            except ImportError:
                # yaml 不可用，用简单解析
                with open(config_path) as f:
                    for line in f:
                        line = line.strip()
                        if line.startswith("api_key:"):
                            val = line.split("api_key:", 1)[1].strip()
                            api_key = val.strip('"').strip("'")
                            break

    if not api_key:
        print("ERROR: 未配置 API Key。请设置 AICOPY_API_KEY 环境变量或创建 config.yaml")
        sys.exit(1)

    # 读取分镜
    with open(args.storyboard) as f:
        storyboard = json.load(f)

    scenes = storyboard.get("scenes", [])
    if not scenes:
        print("ERROR: 分镜中没有场景")
        sys.exit(1)

    # 创建输出目录
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # 初始化 API
    api = VideoAPI(api_key, args.base_url)

    # 逐场景生成
    scene_videos = []
    for scene in scenes:
        scene_id = scene["id"]
        prompt = scene.get("visual_prompt", scene.get("description", ""))
        duration = scene.get("duration", 6)
        name = scene.get("name", f"scene_{scene_id}")

        print(f"\n=== Scene {scene_id}: {name} ({duration}s) ===")
        print(f"  Prompt: {prompt[:80]}...")

        # 创建任务
        result = api.create_video(
            model=args.model,
            prompt=prompt,
            duration=min(duration, 10),  # API 限制
            aspect_ratio=args.aspect_ratio,
            resolution=args.resolution,
        )

        # 提取 task_id
        task_id = result.get("id") or result.get("task_id")
        if not task_id:
            print(f"  ERROR: 未获取到 task_id: {json.dumps(result)[:200]}")
            continue

        print(f"  Task ID: {task_id}")

        # 轮询等待完成
        poll_result = api.poll_task(task_id)
        if poll_result["status"] != "success":
            print(f"  FAILED: {poll_result.get('error', 'Unknown')}")
            continue

        video_url = poll_result["video_url"]
        if not video_url:
            print("  ERROR: 未获取到视频 URL")
            continue

        # 下载视频
        scene_path = output_dir / f"scene_{scene_id:02d}_{timestamp}.mp4"
        print(f"  Downloading: {video_url[:60]}...")
        api.download_video(video_url, str(scene_path))
        scene_videos.append(str(scene_path))
        print(f"  Saved: {scene_path}")

    # 输出结果
    result = {
        "storyboard": args.storyboard,
        "model": args.model,
        "resolution": args.resolution,
        "aspect_ratio": args.aspect_ratio,
        "scenes_generated": len(scene_videos),
        "total_scenes": len(scenes),
        "output_files": scene_videos,
    }

    result_path = output_dir / f"result_{timestamp}.json"
    with open(result_path, "w") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"\n=== Done ===")
    print(f"Generated {len(scene_videos)}/{len(scenes)} scenes")
    print(f"Output: {output_dir}")
    print(f"Result: {result_path}")


if __name__ == "__main__":
    main()
