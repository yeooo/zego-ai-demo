"""
可灵AI 图生视频生成

API文档：
- Endpoint: POST https://api-beijing.klingai.com/v1/videos/image2video
- 认证: JWT Bearer Token (access_key + secret_key)
- 输入: 图片 (jpg/png, ≤10MB, ≥300px)
- 输出: MP4, 720P/1080P/4K, 3-15秒

Prompt写法（最佳实践）：
- 主体 + 运动 + 镜头语言 + 光影氛围
- 英文prompt效果更好
- 负面prompt避免变形/模糊
"""

import os
import time
import base64
import jwt
import requests
from pathlib import Path


# ============ 可灵AI API ============

class KlingAI:
    """可灵AI 视频生成器"""

    def __init__(self, access_key: str = None, secret_key: str = None):
        self.access_key = access_key or os.environ.get("KLING_ACCESS_KEY")
        self.secret_key = secret_key or os.environ.get("KLING_SECRET_KEY")
        if not self.access_key or not self.secret_key:
            raise ValueError("需要设置 KLING_ACCESS_KEY 和 KLING_SECRET_KEY")
        self.base_url = "https://api-beijing.klingai.com"

    def _get_token(self) -> str:
        """生成JWT token"""
        headers = {"alg": "HS256", "typ": "JWT"}
        payload = {
            "iss": self.access_key,
            "exp": int(time.time()) + 1800,  # 30分钟有效
            "nbf": int(time.time()) - 5,
        }
        return jwt.encode(payload, self.secret_key, headers=headers)

    def _read_image(self, image_path: str) -> tuple[str, str]:
        """
        读取图片并转为base64

        Returns:
            (base64字符串, 文件扩展名)
        """
        with open(image_path, "rb") as f:
            data = f.read()
        ext = Path(image_path).suffix.lower().lstrip(".")
        return base64.b64encode(data).decode("utf-8"), ext

    def generate_video(
        self,
        image_path: str,
        prompt: str,
        negative_prompt: str = None,
        duration: int = 5,
        mode: str = "std",
        camera_control: dict = None,
        model_name: str = "kling-v1",
        timeout: int = 180,
    ) -> str:
        """
        生成视频

        Args:
            image_path: 参考图片路径
            prompt: 正向提示词（英文效果更好）
            negative_prompt: 负向提示词
            duration: 视频时长 (3-15秒)
            mode: std(720P) / pro(1080P) / 4k(4K)
            camera_control: 运镜控制
            model_name: 模型版本
            timeout: 轮询超时时间（秒）

        Returns:
            生成的视频文件路径（保存到output目录）
        """
        # 1. 读取图片
        image_b64, ext = self._read_image(image_path)
        if ext not in ["jpg", "jpeg", "png"]:
            raise ValueError(f"不支持的图片格式: {ext}，仅支持 jpg/jpeg/png")

        # 2. 构建请求
        url = f"{self.base_url}/v1/videos/image2video"
        headers = {
            "Authorization": f"Bearer {self._get_token()}",
            "Content-Type": "application/json",
        }

        payload = {
            "model_name": model_name,
            "image": f"data:image/{ext};base64,{image_b64}",
            "prompt": prompt,
            "duration": str(duration),
            "mode": mode,
        }

        if negative_prompt:
            payload["negative_prompt"] = negative_prompt

        if camera_control:
            payload["camera_control"] = camera_control

        # 3. 提交任务
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()

        task_id = result.get("data", {}).get("task_id")
        if not task_id:
            raise ValueError(f"提交任务失败: {result}")

        print(f"任务已提交: {task_id}")

        # 4. 轮询等待结果
        video_url = self._wait_for_completion(task_id, timeout=timeout)
        return video_url

    def _wait_for_completion(self, task_id: str, timeout: int = 180) -> str:
        """轮询任务状态直到完成"""
        url = f"{self.base_url}/v1/videos/image2video/{task_id}"
        headers = {"Authorization": f"Bearer {self._get_token()}"}

        start_time = time.time()
        while time.time() - start_time < timeout:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            result = response.json()

            status = result.get("data", {}).get("status")
            print(f"任务状态: {status}")

            if status == "completed":
                video_url = result["data"]["videos"][0].get("url")
                if not video_url:
                    raise ValueError(f"任务完成但无视频URL: {result}")
                return video_url
            elif status in ["failed", "error"]:
                raise ValueError(f"任务失败: {result}")
            else:
                # pending, processing
                time.sleep(10)

        raise TimeoutError(f"任务超时（{timeout}秒）: {task_id}")


# ============ Prompt 生成函数 ============

def build_product_showcase_prompt(
    product_name: str = None,
    camera: str = "slow pan left",
    lighting: str = "soft studio lighting",
    style: str = "clean white background",
) -> str:
    """
    构建商品展示视频的prompt

    Args:
        product_name: 商品名称（英文）
        camera: 镜头运动
        lighting: 灯光描述
        style: 背景风格

    Returns:
        英文prompt字符串
    """
    parts = []

    if product_name:
        parts.append(f"A {product_name}")
    else:
        parts.append("The product")

    parts.append("on " + style)
    parts.append(camera)
    parts.append(lighting)
    parts.append("shallow depth of field")
    parts.append("product in sharp focus")
    parts.append("high detail")
    parts.append("professional photography")

    return ", ".join(parts)


def get_negative_prompt(realistic: bool = True) -> str:
    """
    获取负面prompt

    Args:
        realistic: 是否写实风格（写实风格加更多负面词）

    Returns:
        负面prompt字符串
    """
    base = "低分辨率、模糊、暗色调、颗粒感、多手指、变形肢体、水印、文字、logo、边框、抖动、闪白"

    if realistic:
        base += "、动画、模糊、变形、毁容、低质量、拼贴、标志、抽象、插图、计算机生成、扭曲"

    return base


# ============ 主函数 ============

def generate_product_video(
    image_path: str,
    output_dir: str = "./output",
    product_name: str = None,
    duration: int = 5,
    mode: str = "std",
    camera: str = "slow pan left",
    access_key: str = None,
    secret_key: str = None,
) -> str:
    """
    生成商品展示视频的完整流程

    Returns:
        生成的视频文件路径
    """
    os.makedirs(output_dir, exist_ok=True)

    # 构建prompt
    prompt = build_product_showcase_prompt(
        product_name=product_name,
        camera=camera,
    )
    negative = get_negative_prompt(realistic=True)

    print(f"使用Prompt: {prompt}")
    print(f"使用负面Prompt: {negative}")

    # 生成视频
    kling = KlingAI(access_key=access_key, secret_key=secret_key)
    video_url = kling.generate_video(
        image_path=image_path,
        prompt=prompt,
        negative_prompt=negative,
        duration=duration,
        mode=mode,
    )

    print(f"视频生成完成: {video_url}")

    # 下载视频到本地
    output_path = os.path.join(output_dir, f"product_video_{int(time.time())}.mp4")
    response = requests.get(video_url, timeout=60)
    response.raise_for_status()
    with open(output_path, "wb") as f:
        f.write(response.content)

    return output_path


if __name__ == "__main__":
    import tempfile

    print("KlingAI 模块已加载")
    print("使用方法: generate_product_video(image_path='path/to/image.jpg')")
    print("需要配置环境变量: KLING_ACCESS_KEY, KLING_SECRET_KEY")
