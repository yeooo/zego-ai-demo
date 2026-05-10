"""
视频合并：商品展示视频 + TTS配音

使用 FFmpeg 合并音频和视频

验收标准：
- 端到端成功率 ≥ 70%
- 端到端耗时 ≤ 10分钟/条
- 音频视频同步
- 输出 MP4，可直接播放
"""

import os
import subprocess
import shutil
from pathlib import Path


def merge_video_audio(
    video_path: str,
    audio_path: str,
    output_path: str = None,
    ffmpeg_path: str = None,
) -> str:
    """
    合并视频和音频

    Args:
        video_path: 视频文件路径
        audio_path: 音频文件路径
        output_path: 输出文件路径（不指定则自动生成）
        ffmpeg_path: ffmpeg路径（不指定则用系统默认）

    Returns:
        输出文件路径
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"视频文件不存在: {video_path}")
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"音频文件不存在: {audio_path}")

    if output_path is None:
        output_path = str(Path(video_path).with_suffix("")) + "_with_audio.mp4"

    # 查找ffmpeg
    if ffmpeg_path and os.path.exists(ffmpeg_path):
        ffmpeg_cmd = ffmpeg_path
    else:
        ffmpeg_cmd = shutil.which("ffmpeg")
        if not ffmpeg_cmd:
            raise EnvironmentError("ffmpeg 未安装，请先安装: brew install ffmpeg")

    # 检查视频和音频时长
    video_duration = get_duration(video_path, ffmpeg_cmd)
    audio_duration = get_duration(audio_path, ffmpeg_cmd)

    print(f"视频时长: {video_duration:.2f}秒")
    print(f"音频时长: {audio_duration:.2f}秒")

    # 如果音频比视频长，截断音频
    if audio_duration > video_duration + 0.5:
        # 视频太短，需要循环或截断
        print(f"警告: 音频({audio_duration:.1f}s)比视频({video_duration:.1f}s)长")

    # 执行合并
    cmd = [
        ffmpeg_cmd,
        "-y",  # 覆盖输出
        "-i", video_path,
        "-i", audio_path,
        "-c:v", "copy",  # 视频流直接复制
        "-c:a", "aac",   # 音频转AAC
        "-b:a", "192k",
        "-shortest",     # 以最短的为准
        "-map", "0:v:0",
        "-map", "1:a:0",
        output_path,
    ]

    print(f"执行: {' '.join(cmd)}")

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg合并失败: {result.stderr}")

    # 验证输出
    if not os.path.exists(output_path):
        raise RuntimeError(f"合并后文件未生成: {output_path}")

    output_duration = get_duration(output_path, ffmpeg_cmd)
    print(f"合并完成: {output_path} (时长: {output_duration:.2f}秒)")

    return output_path


def get_duration(file_path: str, ffmpeg_path: str = None) -> float:
    """获取媒体文件时长（秒）"""
    if ffmpeg_path is None:
        ffmpeg_path = shutil.which("ffmpeg") or "ffmpeg"

    cmd = [
        ffmpeg_path,
        "-i", file_path,
        "-f", "null",
        "-",
    ]

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
    )

    # 解析时长
    import re
    match = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", result.stderr)
    if match:
        h, m, s = match.groups()
        return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0


def has_ffmpeg() -> bool:
    """检查ffmpeg是否可用"""
    return shutil.which("ffmpeg") is not None


if __name__ == "__main__":
    print(f"FFmpeg可用: {has_ffmpeg()}")
    if has_ffmpeg():
        print(f"FFmpeg路径: {shutil.which('ffmpeg')}")
