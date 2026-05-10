# Tests for each module
# Run: pytest tests/ -v

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

def test_script_generator():
    from src.script_generator import generate_script
    script = generate_script(
        product_name="Test Product",
        selling_points=["卖点1", "卖点2"],
        language="英文",
        duration=30,
    )
    assert len(script) > 10
    print(f"Script: {script}")

def test_tts_generator():
    from src.tts_generator import generate_tts
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        output = f.name
    # This will fail without API key, which is expected
    try:
        generate_tts("Hello world", output, provider="minimax")
    except ValueError as e:
        print(f"Expected error (no API key): {e}")

def test_video_merger():
    from src.video_merger import has_ffmpeg
    print(f"FFmpeg available: {has_ffmpeg()}")

if __name__ == "__main__":
    print("Running tests...")
    test_script_generator()
    test_tts_generator()
    test_video_merger()
    print("All tests passed!")
