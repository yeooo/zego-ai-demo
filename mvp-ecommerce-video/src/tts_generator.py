"""
TTS 配音生成

支持：MiniMax TTS、火山引擎 TTS

TTS参数（基于最佳实践）：
- 语速：+20%（略快更有活力）
- 音调：+15Hz（稍高音调更有热情感）
- 停顿：逗号=0.3秒，句号=段落停顿
"""

import os
import base64
import hashlib
import time
import requests
from pathlib import Path


# ============ MiniMax TTS ============

def generate_with_minimax(
    text: str,
    output_path: str,
    voice_id: str = "male-qn_qingse",
    speed: float = 1.2,
    api_key: str = None,
) -> str:
    """
    使用 MiniMax TTS 生成配音

    Args:
        text: 配音文本
        output_path: 输出文件路径 (.mp3)
        voice_id: 音色ID
        speed: 语速 (0.5-2.0, 1.0=正常)
        api_key: API key

    Returns:
        输出文件路径
    """
    if api_key is None:
        api_key = os.environ.get("MINIMAX_API_KEY")
    if api_key is None:
        raise ValueError("需要设置 MINIMAX_API_KEY")

    url = "https://api.minimax.chat/v1/t2a_v2"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "Speech-02",
        "text": text,
        "stream": False,
        "voice_setting": {
            "voice_id": voice_id,
            "speed": speed,
            "pitch": 0,
            "volume": 0,
            "ext": "mp3",
        },
    }

    response = requests.post(url, headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    result = response.json()

    # 解析返回的音频数据
    if "data" in result and "bits" in result["data"]:
        audio_data = base64.b64decode(result["data"]["bits"])
        with open(output_path, "wb") as f:
            f.write(audio_data)
        return output_path
    else:
        raise ValueError(f"MiniMax TTS 返回格式异常: {result}")


# ============ 火山引擎 TTS ============

def generate_with_volcengine(
    text: str,
    output_path: str,
    voice_type: str = "BV700_streaming",
    speed: int = 20,  # -50~50, 20=+20%
    pitch: int = 0,
    volume: int = 0,
    api_key: str = None,
) -> str:
    """
    使用火山引擎 TTS 生成配音

    Args:
        text: 配音文本
        output_path: 输出文件路径 (.mp3)
        voice_type: 音色类型
        speed: 语速 (-50~50, 20=+20%)
        pitch: 音调 (-50~50)
        volume: 音量 (-50~50)
        api_key: API key

    Returns:
        输出文件路径
    """
    if api_key is None:
        api_key = os.environ.get("VOLCENGINE_TTS_API_KEY")
    if api_key is None:
        raise ValueError("需要设置 VOLCENGINE_TTS_API_KEY")

    url = "https://openspeech.bytedance.com/api/v3/tts"

    headers = {
        "Content-Type": "application/json",
        "Authorization": api_key,
    }
    payload = {
        "appid": "ts1656685377",
        "voice_type": voice_type,
        "encoding": "mp3",
        "speed_ratio": (100 + speed) / 100,  # 转为比例
        "pitch_ratio": (100 + pitch) / 100,
        "volume_ratio": (100 + volume) / 100,
        "text": text,
        "token": "dummy",  # 需替换为真实token
        "timestamp": int(time.time()),
    }

    response = requests.post(url, headers=headers, json=payload, timeout=60)

    if response.status_code == 200:
        # 火山TTS返回二进制音频
        with open(output_path, "wb") as f:
            f.write(response.content)
        return output_path
    else:
        raise ValueError(f"火山TTS 调用失败: {response.status_code} {response.text}")


# ============ 主函数 ============

def generate_tts(
    text: str,
    output_path: str,
    provider: str = "minimax",
    language: str = "英文",
    **kwargs,
) -> str:
    """
    统一TTS入口

    Args:
        text: 配音文本
        output_path: 输出文件路径
        provider: "minimax" 或 "volcengine"
        language: 语言（用于选择音色）

    Returns:
        输出文件路径
    """
    # 语言到音色的映射
    voice_map = {
        "英文": {
            "minimax": "male-qn_qingse",  # 男声-清澈
            "volcengine": "BV700_streaming",
        },
        "中文": {
            "minimax": "female-tianmei",  # 女声-甜美
            "volcengine": "BV301_streaming",
        },
        "西班牙语": {
            "minimax": "male-qn_qingse",
            "volcengine": "BV700_streaming",
        },
        "日语": {
            "minimax": "female-tianmei",
            "volcengine": "BV301_streaming",
        },
    }

    voice_id = voice_map.get(language, voice_map["英文"]).get(provider, "male-qn_qingse")

    if provider == "minimax":
        return generate_with_minimax(text, output_path, voice_id=voice_id, **kwargs)
    elif provider == "volcengine":
        return generate_with_volcengine(text, output_path, voice_type=voice_id, **kwargs)
    else:
        raise ValueError(f"不支持的TTS提供商: {provider}")


if __name__ == "__main__":
    # 测试
    import tempfile

    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        output = f.name

    script = "Tired of daily charging? This smartwatch goes 7 days on a single charge. Waterproof. Fitness tracking. Tap the link to get yours."

    try:
        path = generate_tts(script, output, provider="minimax", language="英文")
        print(f"生成成功: {path}")
    except Exception as e:
        print(f"生成失败（预期，API key未配置）: {e}")
