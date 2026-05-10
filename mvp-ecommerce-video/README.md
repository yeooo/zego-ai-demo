# mvp-ecommerce-video

电商商品视频生成工具：图片 → AI营销脚本 → TTS配音 → 可灵AI视频 → 合并输出

## 功能

- 上传商品图片，AI自动生成营销配音脚本
- 支持多语言配音（英文/中文/西班牙语/日语/法语/德语）
- 可灵AI生成商品展示视频
- FFmpeg合并音视频，输出MP4

## 安装

```bash
pip install -r requirements.txt

# 安装 ffmpeg（macOS）
brew install ffmpeg
```

## 配置

复制 `.env.example` 为 `.env`，填入你的 API keys：

```bash
cp .env.example .env
```

需要的 API keys：
- 可灵AI（快手）：`KLING_ACCESS_KEY` + `KLING_SECRET_KEY`
- MiniMax TTS：`MINIMAX_API_KEY`
- LLM（脚本生成）：`LLM_API_KEY`

## 使用

```bash
python main.py \
  --image path/to/product.jpg \
  --name "Wireless Earbuds" \
  --points "40小时续航" "防水防汗" "高清音质" \
  --language 英文 \
  --market 美国 \
  --duration 5 \
  --output ./output
```

## 流程

```
图片 → 营销脚本 → TTS配音 → 可灵AI视频 → 合并 → MP4
```

## 项目结构

```
mvp-ecommerce-video/
├── src/
│   ├── script_generator.py   # LLM 生成营销脚本
│   ├── tts_generator.py       # TTS 配音生成
│   ├── video_generator.py     # 可灵AI 视频生成
│   ├── video_merger.py        # FFmpeg 合并
│   └── pipeline.py            # 完整流程串联
├── prompts/
│   └── script_prompt.md       # 脚本 prompt 模板
├── tests/
│   └── test_modules.py        # 各模块测试
├── .env.example
├── requirements.txt
├── main.py
└── README.md
```
