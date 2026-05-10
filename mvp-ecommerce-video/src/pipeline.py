"""
完整流程串联：商品图片 → 营销脚本 → TTS配音 → 商品视频 → 合并输出

流程：
1. 上传商品图片
2. LLM生成营销脚本
3. TTS生成配音
4. 可灵AI生成商品展示视频
5. 合并视频+音频
6. 输出MP4

验收标准（P0-4 全链路串通）：
- 端到端成功率 ≥ 70%
- 端到端耗时 ≤ 10分钟/条
- 音频视频同步
- 输出MP4，可直接播放
"""

import os
import time
import tempfile
from pathlib import Path
from typing import Optional

from .script_generator import generate_script
from .tts_generator import generate_tts
from .video_generator import generate_product_video, build_product_showcase_prompt, get_negative_prompt
from .video_merger import merge_video_audio, has_ffmpeg


class EcommerceVideoPipeline:
    """
    电商商品视频生成完整流程

    使用示例：
        pipeline = EcommerceVideoPipeline(
            image_path="path/to/product.jpg",
            product_name="Wireless Earbuds",
            selling_points=["40小时续航", "防水防汗", "高清音质"],
            language="英文",
        )
        output_path = pipeline.run()
    """

    def __init__(
        self,
        image_path: str,
        product_name: str,
        selling_points: list[str],
        language: str = "英文",
        target_market: str = "美国",
        video_duration: int = 5,
        video_mode: str = "std",
        tts_provider: str = "minimax",
        output_dir: str = "./output",
        # API keys（不传则从环境变量读取）
        llm_api_key: str = None,
        tts_api_key: str = None,
        kling_access_key: str = None,
        kling_secret_key: str = None,
    ):
        self.image_path = image_path
        self.product_name = product_name
        self.selling_points = selling_points
        self.language = language
        self.target_market = target_market
        self.video_duration = video_duration
        self.video_mode = video_mode
        self.tts_provider = tts_provider
        self.output_dir = output_dir
        self.llm_api_key = llm_api_key
        self.tts_api_key = tts_api_key
        self.kling_access_key = kling_access_key
        self.kling_secret_key = kling_secret_key

        # 临时文件
        self._temp_dir = tempfile.mkdtemp()
        self._script = None
        self._audio_path = None
        self._video_path = None
        self._final_path = None

    def step1_generate_script(self) -> str:
        """Step 1: 生成营销脚本"""
        print("\n" + "=" * 50)
        print("Step 1: 生成营销脚本")
        print("=" * 50)

        self._script = generate_script(
            product_name=self.product_name,
            selling_points=self.selling_points,
            language=self.language,
            duration=self.video_duration * 2,  # 配音时长约视频的2倍
            target_market=self.target_market,
            api_key=self.llm_api_key,
        )

        print(f"生成的脚本:\n{self._script}")
        return self._script

    def step2_generate_audio(self) -> str:
        """Step 2: 生成TTS配音"""
        print("\n" + "=" * 50)
        print("Step 2: 生成TTS配音")
        print("=" * 50)

        audio_path = os.path.join(self._temp_dir, f"audio_{int(time.time())}.mp3")

        self._audio_path = generate_tts(
            text=self._script,
            output_path=audio_path,
            provider=self.tts_provider,
            language=self.language,
            api_key=self.tts_api_key,
        )

        print(f"音频生成完成: {self._audio_path}")
        return self._audio_path

    def step3_generate_video(self) -> str:
        """Step 3: 生成商品展示视频"""
        print("\n" + "=" * 50)
        print("Step 3: 生成商品展示视频")
        print("=" * 50)

        self._video_path = generate_product_video(
            image_path=self.image_path,
            output_dir=self._temp_dir,
            product_name=self.product_name,
            duration=self.video_duration,
            mode=self.video_mode,
            access_key=self.kling_access_key,
            secret_key=self.kling_secret_key,
        )

        print(f"视频生成完成: {self._video_path}")
        return self._video_path

    def step4_merge(self) -> str:
        """Step 4: 合并视频和音频"""
        print("\n" + "=" * 50)
        print("Step 4: 合并视频和音频")
        print("=" * 50)

        if not has_ffmpeg():
            raise EnvironmentError("ffmpeg 未安装，无法合并视频")

        os.makedirs(self.output_dir, exist_ok=True)
        output_path = os.path.join(
            self.output_dir,
            f"final_{self.product_name.replace(' ', '_')}_{int(time.time())}.mp4"
        )

        self._final_path = merge_video_audio(
            video_path=self._video_path,
            audio_path=self._audio_path,
            output_path=output_path,
        )

        print(f"合并完成: {self._final_path}")
        return self._final_path

    def run(self) -> str:
        """
        运行完整流程

        Returns:
            最终输出文件路径
        """
        start_time = time.time()

        try:
            self.step1_generate_script()
            self.step2_generate_audio()
            self.step3_generate_video()
            self.step4_merge()

            elapsed = time.time() - start_time
            print("\n" + "=" * 50)
            print(f"完成！总耗时: {elapsed:.1f}秒")
            print(f"输出文件: {self._final_path}")
            print("=" * 50)

            return self._final_path

        except Exception as e:
            print(f"\n流程出错: {e}")
            raise

    def cleanup(self):
        """清理临时文件"""
        import shutil
        if os.path.exists(self._temp_dir):
            shutil.rmtree(self._temp_dir)


def run_pipeline(
    image_path: str,
    product_name: str,
    selling_points: list[str],
    language: str = "英文",
    **kwargs,
) -> str:
    """
    便捷函数：运行完整流程

    Args:
        image_path: 商品图片路径
        product_name: 商品名称
        selling_points: 核心卖点列表
        language: 配音语言
        **kwargs: 其他参数传给 EcommerceVideoPipeline

    Returns:
        最终输出文件路径
    """
    pipeline = EcommerceVideoPipeline(
        image_path=image_path,
        product_name=product_name,
        selling_points=selling_points,
        language=language,
        **kwargs,
    )
    return pipeline.run()
