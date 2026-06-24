#!/usr/bin/env python3
"""
快速测试 - 验证 API Key 是否有效
"""

import os
import sys

# 设置新的 API Key
API_KEY = "sk-c1e6169256084d338019ac3f13060d1d"

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from openai import OpenAI

# 创建客户端
client = OpenAI(
    api_key=API_KEY,
    base_url="https://api.deepseek.com"
)

print("正在测试 DeepSeek API...")
print(f"API Key: {API_KEY[:10]}...{API_KEY[-4:]}")
print(f"Base URL: https://api.deepseek.com")
print(f"Model: deepseek-chat")
print("-" * 60)

try:
    # 简单测试：发送一条消息
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "user", "content": "你好，请回复'API 测试成功'"}
        ],
        max_tokens=50
    )

    reply = response.choices[0].message.content
    print(f"\n✓ API 调用成功！")
    print(f"\n模型回复: {reply}")
    print(f"\nUsage:")
    print(f"  Prompt tokens: {response.usage.prompt_tokens}")
    print(f"  Completion tokens: {response.usage.completion_tokens}")
    print(f"  Total tokens: {response.usage.total_tokens}")

    print("\n" + "=" * 60)
    print("API Key 有效！可以运行完整的 Agent Demo")
    print("=" * 60)

except Exception as e:
    print(f"\n✗ API 调用失败！")
    print(f"\n错误: {e}")

    error_msg = str(e)
    if "402" in error_msg or "Insufficient Balance" in error_msg:
        print("\n原因: 账户余额不足 (402 Insufficient Balance)")
        print("解决: 请访问 https://platform.deepseek.com/ 充值")
    elif "401" in error_msg or "Unauthorized" in error_msg:
        print("\n原因: API Key 无效或已过期 (401 Unauthorized)")
        print("解决: 请检查 API Key 是否正确")
    elif "429" in error_msg or "rate limit" in error_msg.lower():
        print("\n原因: 请求频率超限 (429 Rate Limit)")
        print("解决: 请稍后再试")
    else:
        print(f"\n未知错误，请检查网络连接或 API 配置")

    sys.exit(1)
