"""
mvp-ecommerce-video 入口脚本

用法：
    python main.py --image path/to/image.jpg \
                   --name "Wireless Earbuds" \
                   --points "40小时续航" "防水防汗" "高清音质" \
                   --language 英文

环境变量（可选，也可传参数）：
    export KLING_ACCESS_KEY=xxx
    export KLING_SECRET_KEY=xxx
    export MINIMAX_API_KEY=xxx
    export LLM_API_KEY=xxx
"""

import argparse
import os
import sys

# 添加src目录到路径
sys.path.insert(0, os.path.dirname(__file__))

from src.pipeline import run_pipeline


def main():
    parser = argparse.ArgumentParser(description="电商商品视频生成工具")
    parser.add_argument("--image", "-i", required=True, help="商品图片路径")
    parser.add_argument("--name", "-n", required=True, help="商品名称")
    parser.add_argument(
        "--points", "-p",
        nargs="+",
        required=True,
        help="核心卖点（多个用空格分隔）"
    )
    parser.add_argument(
        "--language", "-l",
        default="英文",
        choices=["英文", "中文", "西班牙语", "日语", "法语", "德语"],
        help="配音语言"
    )
    parser.add_argument(
        "--market", "-m",
        default="美国",
        help="目标市场"
    )
    parser.add_argument(
        "--duration", "-d",
        type=int,
        default=5,
        help="视频时长（秒，3-15）"
    )
    parser.add_argument(
        "--mode", "-mo",
        default="std",
        choices=["std", "pro", "4k"],
        help="视频清晰度模式"
    )
    parser.add_argument(
        "--output", "-o",
        default="./output",
        help="输出目录"
    )
    parser.add_argument(
        "--tts",
        default="minimax",
        choices=["minimax", "volcengine"],
        help="TTS提供商"
    )

    args = parser.parse_args()

    # 验证图片
    if not os.path.exists(args.image):
        print(f"错误: 图片文件不存在: {args.image}")
        sys.exit(1)

    print("=" * 60)
    print("电商商品视频生成工具")
    print("=" * 60)
    print(f"商品图片: {args.image}")
    print(f"商品名称: {args.name}")
    print(f"核心卖点: {', '.join(args.points)}")
    print(f"配音语言: {args.language}")
    print(f"目标市场: {args.market}")
    print(f"视频时长: {args.duration}秒")
    print(f"视频模式: {args.mode}")
    print(f"TTS: {args.tts}")
    print(f"输出目录: {args.output}")
    print("=" * 60)

    try:
        output_path = run_pipeline(
            image_path=args.image,
            product_name=args.name,
            selling_points=args.points,
            language=args.language,
            target_market=args.market,
            video_duration=args.duration,
            video_mode=args.mode,
            tts_provider=args.tts,
            output_dir=args.output,
        )
        print(f"\n✅ 完成！输出文件: {output_path}")
    except Exception as e:
        print(f"\n❌ 失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
