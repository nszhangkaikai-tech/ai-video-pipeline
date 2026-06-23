#!/usr/bin/env python3
"""
预检脚本 - 检查可用工具和 Provider
在创作前必须执行，确保工具可用性。
"""
import json
import os
import ssl
import urllib.request
from pathlib import Path


# Provider 配置
PROVIDERS = {
    "aicopy.top": {
        "name": "aicopy.top (正寒AIGC)",
        "base_url": "https://api.aicopy.top",
        "env_key": "AICOPY_API_KEY",
        "config_path": "~/.hermes/skills/ai-video-gen/config.yaml",
        "capabilities": {
            "video_generation": {
                "tools": ["grok_video", "sora_v3_video", "firefly_video"],
                "status": "needs_permission",
                "note": "需开通视频模型权限"
            },
            "image_generation": {
                "tools": ["gpt_image", "firefly_image"],
                "status": "available",
                "models": ["gpt-image-2", "firefly-gpt-image-*"]
            },
            "tts": {"status": "unavailable"},
            "music": {"status": "unavailable"},
        }
    },
    "bailian": {
        "name": "百炼 (DashScope)",
        "base_url": "https://dashscope.aliyuncs.com",
        "env_key": "DASHSCOPE_API_KEY",
        "capabilities": {
            "video_generation": {
                "tools": ["bl_video"],
                "status": "available",
                "models": ["happyhorse-1.0-t2v", "happyhorse-1.0-i2v"]
            },
            "image_generation": {
                "tools": ["bl_image"],
                "status": "available",
                "models": ["qwen-image-2.0"]
            },
            "tts": {
                "tools": ["bl_tts"],
                "status": "available",
                "models": ["cosyvoice-v3-flash"]
            },
            "music": {"status": "unavailable"},
        }
    },
    "fal": {
        "name": "FAL.ai",
        "base_url": "https://fal.run",
        "env_key": "FAL_KEY",
        "capabilities": {
            "video_generation": {
                "tools": ["fal_video"],
                "status": "needs_api_key",
                "models": ["veo3", "kling", "minimax"]
            },
            "image_generation": {
                "tools": ["fal_image"],
                "status": "needs_api_key",
                "models": ["flux-pro", "recraft"]
            },
            "music": {
                "tools": ["fal_music"],
                "status": "needs_api_key",
                "models": ["suno"]
            },
        }
    },
    "local": {
        "name": "本地工具",
        "capabilities": {
            "compose": {
                "tools": ["ffmpeg"],
                "status": "check",
                "command": "ffmpeg -version"
            },
            "tts": {
                "tools": ["piper_tts"],
                "status": "check",
                "command": "piper --version"
            }
        }
    }
}


def check_api_key(provider_config):
    """检查 API Key 是否已配置"""
    env_key = provider_config.get("env_key", "")
    if env_key and os.environ.get(env_key):
        return True

    config_path = provider_config.get("config_path", "")
    if config_path:
        full_path = os.path.expanduser(config_path)
        if os.path.exists(full_path):
            return True

    return False


def check_command(command):
    """检查命令是否可用"""
    import subprocess
    ffmpeg_path = "/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v7.1"
    if "ffmpeg" in command and os.path.exists(ffmpeg_path):
        return True
    try:
        result = subprocess.run(
            command.split(),
            capture_output=True, timeout=5
        )
        return result.returncode == 0
    except:
        return False


def test_aicopy_key():
    """测试 aicopy.top API Key"""
    # 尝试从配置文件读取
    config_path = os.path.expanduser("~/.hermes/skills/ai-video-gen/config.yaml")
    api_key = ""

    if os.path.exists(config_path):
        try:
            import yaml
            with open(config_path) as f:
                config = yaml.safe_load(f)
                api_key = config.get("api", {}).get("api_key", "")
        except:
            pass

    if not api_key:
        api_key = os.environ.get("AICOPY_API_KEY", "")

    if not api_key:
        return {"available": False, "reason": "API Key 未配置"}

    # 测试连接
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    try:
        req = urllib.request.Request(
            "https://api.aicopy.top/v1/models",
            headers={"Authorization": f"Bearer {api_key}"}
        )
        resp = urllib.request.urlopen(req, context=ctx, timeout=10)
        data = json.loads(resp.read())

        if "data" in data:
            models = [m["id"] for m in data["data"]]
            video_models = [m for m in models if any(k in m.lower() for k in
                ["video", "sora", "grok", "kling", "veo", "runway"])]

            return {
                "available": True,
                "total_models": len(models),
                "video_models": len(video_models),
                "video_available": len(video_models) > 0,
                "models": models[:10]  # 只显示前10个
            }
        else:
            return {"available": False, "reason": str(data)[:200]}
    except Exception as e:
        return {"available": False, "reason": str(e)[:200]}


def run_preflight():
    """执行预检"""
    print("=" * 60)
    print("AI Video Gen - Preflight Check")
    print("=" * 60)

    results = {}

    for provider_id, provider in PROVIDERS.items():
        print(f"\n--- {provider['name']} ---")
        provider_result = {"name": provider["name"]}

        for cap_name, cap_config in provider.get("capabilities", {}).items():
            status = cap_config.get("status", "unknown")

            if status == "check":
                # 需要检查命令
                command = cap_config.get("command", "")
                available = check_command(command) if command else False
                status = "available" if available else "unavailable"
            elif status in ("needs_api_key", "needs_permission"):
                # 检查 API Key
                if check_api_key(provider):
                    status = "configured" if cap_name != "video_generation" else "needs_permission"
                else:
                    status = "needs_api_key"

            icon = "✅" if status == "available" else "⚠️" if status in ("configured", "needs_permission") else "❌"
            print(f"  {icon} {cap_name}: {status}")

            provider_result[cap_name] = {
                "status": status,
                "tools": cap_config.get("tools", []),
                "note": cap_config.get("note", "")
            }

        results[provider_id] = provider_result

    # 特殊测试：aicopy.top 视频权限
    print(f"\n--- aicopy.top 视频权限测试 ---")
    test_result = test_aicopy_key()
    if test_result["available"]:
        print(f"  API Key: ✅ 已配置")
        print(f"  总模型数: {test_result['total_models']}")
        print(f"  视频模型: {test_result['video_models']} 个")
        if test_result["video_available"]:
            print(f"  视频可用: ✅")
        else:
            print(f"  视频可用: ❌ (需开通权限)")
    else:
        print(f"  测试失败: {test_result['reason']}")

    # 汇总
    print("\n" + "=" * 60)
    print("能力汇总:")
    print("=" * 60)

    capabilities = ["video_generation", "image_generation", "tts", "music", "compose"]
    for cap in capabilities:
        available_count = 0
        total_count = 0
        for provider_id, provider_result in results.items():
            if cap in provider_result:
                total_count += 1
                if provider_result[cap]["status"] in ("available", "configured"):
                    available_count += 1

        icon = "✅" if available_count > 0 else "❌"
        print(f"  {icon} {cap}: {available_count}/{total_count} configured")

    print("\n" + "=" * 60)
    print("快速升级建议:")
    print("=" * 60)
    print("  1. 安装 ffmpeg: brew install ffmpeg")
    print("  2. 配置百炼 API Key: export DASHSCOPE_API_KEY=your-key")
    print("  3. 开通 aicopy.top 视频权限")
    print("  4. 配置 FAL Key (可选): export FAL_KEY=your-key")

    return results


if __name__ == "__main__":
    run_preflight()
