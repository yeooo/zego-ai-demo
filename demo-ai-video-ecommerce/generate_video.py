#!/usr/bin/env python3
"""
AI Video Ecommerce Demo
生成电商产品展示视频 - Seedance 2.0 via PiAPI

Usage:
    python generate_video.py --image-url "..." --prompt "..."
"""

import os
import argparse
import requests
from dotenv import load_dotenv
from urllib.parse import quote

load_dotenv()

# === 配置 ===
PIAPI_KEY = os.getenv("PIAPI_KEY", "")
# PiAPI Seedance 2.0 API 端点
SEEDANCE_URL = "https://api.piapi.ai/api/v1/seedance/task"

# 支持的画面比例
RATIOS = {
    "21:9": {"width": 1920, "height": 820},
    "16:9": {"width": 1280, "height": 720},
    "4:3":  {"width": 1024, "height": 768},
    "1:1":  {"width": 1024, "height": 1024},
    "3:4":  {"width": 768,  "height": 1024},
    "9:16": {"width": 720,  "height": 1280},
}


def parse_args():
    parser = argparse.ArgumentParser(description="AI 视频电商 - 产品展示视频生成")
    parser.add_argument("--image-url", required=True, help="产品图片 URL")
    parser.add_argument("--prompt", required=True, help="视频描述提示词")
    parser.add_argument("--duration", type=int, default=5, help="视频时长（秒），4-15")
    parser.add_argument("--ratio", default="1:1", choices=list(RATIOS.keys()), help="画面比例")
    parser.add_argument("--model", default="seedance-2", choices=["seedance-2", "seedance-2-fast"], help="模型")
    parser.add_argument("--api-key", default="", help="PiAPI Key（可选，默认用环境变量 PIAPI_KEY）")
    return parser.parse_args()


def generate_video(image_url: str, prompt: str, duration: int = 5, ratio: str = "1:1", model: str = "seedance-2", api_key: str = "") -> dict:
    """调用 Seedance 2.0 API 生成视频"""

    key = api_key or PIAPI_KEY
    if not key:
        raise ValueError("需要 PiAPI Key：设置环境变量 PIAPI_KEY 或传入 --api-key")

    ratio_cfg = RATIOS.get(ratio, RATIOS["1:1"])

    # 构建 Seedance 2.0 任务
    # 使用 first_last_frames 模式，以产品图为首帧
    payload = {
        "model": model,
        "mode": "first_last_frames",
        "prompt": prompt,
        "first_frame_url": image_url,
        "duration": duration,
        "aspect_ratio": ratio,
        "resolution": "720p",
        "webhook_url": None,  # 可设置 Webhook 接收完成通知
    }

    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    }

    print(f"🎬 开始生成视频...")
    print(f"   图片: {image_url}")
    print(f"   提示词: {prompt}")
    print(f"   比例: {ratio} | 时长: {duration}s | 模型: {model}")
    print()

    # 第一步：提交生成任务
    response = requests.post(
        f"{SEEDANCE_URL}/task",
        json=payload,
        headers=headers,
        timeout=30,
    )
    result = response.json()
    print("📦 API 响应:")
    print(result)

    if result.get("code") != 0:
        raise Exception(f"API 错误: {result.get('message', 'Unknown error')}")

    task_id = result["data"]["task_id"]
    print(f"\n✅ 任务已提交 | Task ID: {task_id}")
    print("⏳ 等待视频生成（通常 30-60 秒）...")

    # 第二步：轮询任务状态
    status_url = f"{SEEDANCE_URL}/task/{task_id}"

    import time
    for i in range(30):  # 最多等 60 秒
        time.sleep(2)
        status_resp = requests.get(status_url, headers=headers, timeout=20)
        status_data = status_resp.json()
        status = status_data.get("data", {}).get("status", "processing")

        print(f"   [{i+1}/30] 状态: {status}")

        if status == "completed":
            video_url = status_data["data"].get("video_url") or status_data["data"].get("output_url")
            print(f"\n🎉 生成完成!")
            print(f"   视频链接: {video_url}")
            return {"task_id": task_id, "status": "completed", "video_url": video_url}
        elif status == "failed":
            raise Exception(f"生成失败: {status_data.get('message', 'Unknown error')}")
        elif status in ["pending", "queued", "processing"]:
            continue
        else:
            print(f"   未知状态: {status}, 继续等待...")

    return {"task_id": task_id, "status": "timeout", "message": "等待超时，请去 PiAPI Dashboard 查看"}


def main():
    args = parse_args()

    try:
        result = generate_video(
            image_url=args.image_url,
            prompt=args.prompt,
            duration=args.duration,
            ratio=args.ratio,
            model=args.model,
            api_key=args.api_key,
        )
        print("\n" + "="*60)
        print("生成结果:")
        print(result)
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        exit(1)


if __name__ == "__main__":
    main()