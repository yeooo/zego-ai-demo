# -*- coding: utf-8 -*-
"""
LLM 生成电商营销脚本

Prompt设计参考：
- 5段式结构：Hook-Problem-Solution-Proof-CTA
- 聚焦1个核心卖点
- 自然口语化
"""

import os
import json
import requests
from pathlib import Path

# 加载prompt模板
PROMPT_TEMPLATE = Path(__file__).parent.parent / "prompts" / "script_prompt.md"
with open(PROMPT_TEMPLATE, encoding="utf-8") as f:
    _template = f.read()


def generate_script(
    product_name: str,
    selling_points: list[str],
    language: str = "英文",
    duration: int = 30,
    target_market: str = "美国",
    model: str = "gpt-4o",
    api_key: str = None,
    api_base: str = "https://api.minimax.chat/v1",
) -> str:
    """
    生成营销脚本

    Args:
        product_name: 商品名称
        selling_points: 核心卖点列表
        language: 脚本语言
        duration: 目标时长（秒）
        target_market: 目标市场
        model: 使用的模型
        api_key: API key
        api_base: API地址

    Returns:
        生成的脚本内容
    """
    if api_key is None:
        api_key = os.environ.get("LLM_API_KEY")
    if api_key is None:
        raise ValueError("需要设置 LLM_API_KEY")

    word_count = int(duration * 5 * 1.2)  # 语速+20%

    prompt = f"""你是一个专业电商营销文案专家。请根据以下商品信息，
生成一段{language}产品视频配音脚本。

商品信息：
- 名称：{product_name}
- 核心卖点：{', '.join(selling_points)}
- 目标市场：{target_market}
- 时长：{duration}秒

要求：
1. 遵循Hook-Problem-Solution-Proof-CTA结构
2. 聚焦1个核心卖点，不要贪多
3. 语言自然、口语化
4. 包含具体数字和对比
5. 脚本长度约{word_count}字（匹配{duration}秒配音）

直接输出脚本内容，不要解释，不要markdown格式。"""

    # 调用LLM
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7,
        "max_tokens": 1000,
    }

    # 兼容不同API格式
    try:
        response = requests.post(
            f"{api_base}/chat/completions",
            headers=headers,
            json=payload,
            timeout=30,
        )
        response.raise_for_status()
        result = response.json()
        script = result["choices"][0]["message"]["content"].strip()
        return script
    except Exception as e:
        # 降级：如果API不兼容，返回结构化脚本
        return _generate_fallback_script(product_name, selling_points, language, duration)


def _generate_fallback_script(
    product_name: str,
    selling_points: list[str],
    language: str,
    duration: int,
) -> str:
    """Fallback：本地生成基础脚本"""
    main_point = selling_points[0] if selling_points else "高品质"

    scripts = {
        "英文": f"Is finding a reliable {product_name} a challenge? Look no further. {main_point}, designed to make your life easier. Thousands of satisfied customers already trust us. Tap the link below to get yours today!",
        "中文": f"还在为选择{product_name}烦恼吗？{main_point}，让您的生活更轻松。已有数千用户信赖。立即点击下方链接获取！",
        "西班牙语": f"¿Buscando un {product_name} confiable? ¡Lo encontró! {main_point}, diseñado para usted. Miles de clientes satisfechos ya confían en nosotros. ¡Haga clic abajo!",
        "日语": f"{product_name}でお困りですか？{main_point}、あなたの生活をもっと便利に。多くのお客様に選ばれています。今すぐチェック！",
    }

    return scripts.get(language, scripts["英文"])


if __name__ == "__main__":
    # 测试
    script = generate_script(
        product_name="Wireless Earbuds",
        selling_points=["40小时续航", "防水防汗", "高清音质"],
        language="英文",
        duration=30,
        target_market="美国",
    )
    print("生成的脚本：")
    print(script)
