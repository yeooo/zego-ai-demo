# -*- coding: utf-8 -*-
# Tests for each module
# Run: cd mvp-ecommerce-video && python tests/test_modules.py

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_script_generator():
    from src.script_generator import generate_script
    script = generate_script(
        product_name="Test Product",
        selling_points=["卖点1", "卖点2"],
        language="英文",
        duration=30,
    )
    assert len(script) > 10
    print("Script OK:", script[:50])


def test_tts_generator():
    from src.tts_generator import generate_tts
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        output = f.name
    # Expected to fail without API key
    try:
        generate_tts("Hello world", output, provider="minimax")
    except (ValueError, KeyError) as e:
        print("Expected error (no API key):", str(e)[:60])


def test_video_merger():
    from src.video_merger import has_ffmpeg
    print("FFmpeg available:", has_ffmpeg())


if __name__ == "__main__":
    print("Running tests...")
    test_script_generator()
    test_tts_generator()
    test_video_merger()
    print("All tests passed!")
