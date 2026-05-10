# 电商营销脚本 Prompt 模板

## 5段式结构
- Hook（钩子）：前3-5秒，用问题/惊人说法的开场，停住滑动
- Problem（问题）：5-10秒，精准描述用户痛点
- Solution（方案）：10-30秒，用"好处"而非"功能"描述
- Proof（证明）：10-20秒，数据/用户结果/评价
- CTA（行动号召）：5-10秒，一个明确指令

## Prompt
```
你是一个专业电商营销文案专家。请根据以下商品信息，
生成一段{language}产品视频配音脚本。

商品信息：
- 名称：{product_name}
- 核心卖点：{selling_points}
- 目标市场：{target_market}
- 时长：{duration}秒

要求：
1. 遵循Hook-Problem-Solution-Proof-CTA结构
2. 聚焦1个核心卖点，不要贪多
3. 语言自然、口语化
4. 包含具体数字和对比
5. 脚本长度要匹配{duration}秒的配音（语速+20%时约{word_count}字）

输出格式：
直接输出脚本内容，不要解释，不要markdown格式。
```

## 参数
- {language}：英文/西班牙语/日语/法语/德语
- {product_name}：商品名称
- {selling_points}：卖点1、卖点2、卖点3
- {target_market}：目标国家/地区
- {duration}：15/30/60（秒）
- {word_count}：约{ duration * 5 }字（按语速+20%估算）
