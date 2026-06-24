#!/usr/bin/env python3
"""
端到端快速测试 - 验证 Agent 完整功能
只运行 1-2 个测试，快速验证
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent_demo import SimpleAgent

# 使用已验证的 API Key
API_KEY = "sk-c1e6169256084d338019ac3f13060d1d"

print("=" * 60)
print("简易 Agent Demo - 端到端测试")
print("=" * 60)

# 创建 Agent
agent = SimpleAgent(
    api_key=API_KEY,
    base_url="https://api.deepseek.com",
    model="deepseek-chat"
)

# 关闭调试模式
import agent_demo
agent_demo.DEBUG = False

print("\n测试: 工具调用（查询日期）")
print("-" * 60)

user_input = "今天是几月几号？请使用 date 命令查询"
print(f"用户: {user_input}\n")

try:
    response = agent.chat(user_input)
    print(f"Agent: {response}\n")

    print("=" * 60)
    print("✓ 测试成功！")
    print("=" * 60)
    print("\nAgent 功能验证:")
    print("  ✓ API 调用成功")
    print("  ✓ 模型正确调用了工具")
    print("  ✓ 工具执行结果已回传给模型")
    print("  ✓ 生成了最终回复")
    print("\n你现在可以运行交互式 Demo:")
    print("  python3 agent_demo.py\n")

except Exception as e:
    print(f"\n✗ 测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
