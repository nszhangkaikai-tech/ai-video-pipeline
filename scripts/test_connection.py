#!/usr/bin/env python3
"""
API 连接测试脚本
检测 API Key 是否有效，列出可用模型和能力。
"""
import json
import ssl
import sys
import urllib.request
import urllib.error

# 读取配置
def load_config():
    import os
    config_path = os.path.expanduser("~/.hermes/skills/ai-video-gen/config.yaml")
    if os.path.exists(config_path):
        try:
            import yaml
            with open(config_path) as f:
                return yaml.safe_load(f)
        except:
            pass
    return {}

def test_connection(api_key, base_url="https://api.aicopy.top"):
    """测试 API 连接"""
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    result = {
        "connected": False,
        "models_total": 0,
        "models_video": [],
        "resolutions": [],
        "durations": [],
    }

    # 1. 测试连接
    print("1. 测试 API 连接...")
    try:
        req = urllib.request.Request(
            f"{base_url}/v1/models",
            headers={"Authorization": f"Bearer {api_key}"}
        )
        resp = urllib.request.urlopen(req, context=ctx, timeout=10)
        data = json.loads(resp.read())
        models = data.get("data", [])
        result["connected"] = True
        result["models_total"] = len(models)
        print(f"   ✅ 连接成功，{len(models)} 个模型")
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        if e.code == 401:
            print(f"   ❌ HTTP 401: API Key 无效或已过期")
            print(f"      请重新获取 key: https://api.aicopy.top")
        elif e.code == 403:
            print(f"   ❌ HTTP 403: 无权限访问此端点")
        else:
            print(f"   ❌ HTTP {e.code}: {body[:200]}")
        return result
    except Exception as e:
        print(f"   ❌ {str(e)[:200]}")
        return result

    # 2. 筛选视频模型
    print("\n2. 可用视频模型:")
    video_kw = ["video", "sora", "grok", "kling", "veo", "runway", "imagine"]
    video_models = [m for m in models if any(k in m["id"].lower() for k in video_kw)]

    if video_models:
        for m in sorted(video_models, key=lambda x: x["id"]):
            print(f"   ✅ {m['id']}")
            result["models_video"].append(m["id"])
    else:
        print("   ⚠️ 无视频模型（仅图片/文字模型）")

    # 3. 解析分辨率和时长
    print("\n3. 分辨率和时长选项:")
    resolutions = set()
    durations = set()
    for mid in result["models_video"]:
        # 从模型名解析: firefly-veo31-6s-16x9-720p
        parts = mid.split("-")
        for p in parts:
            if "p" in p and p.replace("p", "").isdigit():
                resolutions.add(p)
            if "s" in p and p.replace("s", "").isdigit():
                durations.add(p)

    if resolutions:
        print(f"   分辨率: {', '.join(sorted(resolutions))}")
        result["resolutions"] = sorted(resolutions)
    if durations:
        print(f"   时长: {', '.join(sorted(durations))}")
        result["durations"] = sorted(durations)

    # 4. 测试视频生成（可选）
    print("\n4. 快速测试视频生成...")
    try:
        payload = json.dumps({
            "model": "grok-imagine-video-1.5-fast",
            "prompt": "A simple test",
            "duration": 6, "video_length": 6,
            "aspect_ratio": "16:9", "resolution": "HD",
            "video_config": {"video_length": 6, "aspect_ratio": "16:9", "resolution": "HD", "preset": "normal"}
        }).encode()

        req = urllib.request.Request(f"{base_url}/v1/videos", data=payload,
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}, method="POST")
        resp = urllib.request.urlopen(req, context=ctx, timeout=60)
        r = json.loads(resp.read())
        if r.get("task_id") or r.get("id"):
            print(f"   ✅ 视频生成可用 (task: {r.get('task_id', r.get('id'))[:20]}...)")
            result["video_generation"] = True
        else:
            print(f"   ⚠️ 响应异常: {json.dumps(r)[:200]}")
    except urllib.error.HTTPError as e:
        print(f"   ❌ HTTP {e.code}")
        result["video_generation"] = False
    except Exception as e:
        print(f"   ❌ {str(e)[:100]}")
        result["video_generation"] = False

    return result


def main():
    config = load_config()
    api_key = config.get("api", {}).get("api_key", "")
    base_url = config.get("api", {}).get("base_url", "https://api.aicopy.top")

    if not api_key:
        print("❌ 未配置 API Key")
        print("请编辑 ~/.hermes/skills/ai-video-gen/config.yaml")
        sys.exit(1)

    result = test_connection(api_key, base_url)

    print("\n" + "=" * 50)
    print("连接报告:")
    print("=" * 50)
    print(f"  连接: {'✅' if result['connected'] else '❌'}")
    print(f"  模型总数: {result['models_total']}")
    print(f"  视频模型: {len(result['models_video'])}")
    print(f"  视频生成: {'✅' if result.get('video_generation') else '❌'}")
    print(f"  分辨率: {result['resolutions']}")
    print(f"  时长: {result['durations']}")

    if result["connected"] and result.get("video_generation"):
        print("\n✅ 环境就绪，可以开始生成视频")
    else:
        print("\n⚠️ 环境未就绪，请检查配置")

    return result


if __name__ == "__main__":
    main()
