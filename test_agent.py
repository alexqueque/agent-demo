#!/usr/bin/env python3
"""
测试脚本 - 验证 Agent Demo 的工具执行功能
不需要 API Key 即可运行
"""

import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent_demo import SimpleAgent


def test_execute_command():
    """测试命令执行功能"""
    print("=" * 60)
    print("测试 1: 执行简单命令 (echo)")
    print("=" * 60)

    agent = SimpleAgent(api_key="test", base_url="", model="")
    
    # 测试 echo 命令
    result = agent._execute_command("echo Hello from Agent!")
    print(f"命令: echo Hello from Agent!")
    print(f"成功: {result['success']}")
    print(f"输出: {result['output']}")
    print(f"返回码: {result['returncode']}")
    assert result['success'] == True, "echo 命令应该成功"
    assert "Hello from Agent!" in result['output'], "输出应该包含预期文本"
    print("✓ 测试通过\n")

    print("=" * 60)
    print("测试 2: 执行日期命令 (date)")
    print("=" * 60)
    
    result = agent._execute_command("date")
    print(f"命令: date")
    print(f"成功: {result['success']}")
    print(f"输出: {result['output']}")
    assert result['success'] == True, "date 命令应该成功"
    assert len(result['output']) > 0, "输出不应该为空"
    print("✓ 测试通过\n")

    print("=" * 60)
    print("测试 3: 执行错误命令")
    print("=" * 60)
    
    result = agent._execute_command("nonexistent_command_12345")
    print(f"命令: nonexistent_command_12345")
    print(f"成功: {result['success']}")
    print(f"输出: {result['output']}")
    assert result['success'] == False, "不存在的命令应该失败"
    print("✓ 测试通过\n")

    print("=" * 60)
    print("测试 4: 执行 Python 代码")
    print("=" * 60)
    
    result = agent._execute_command("python3 -c 'print(1+1)'")
    print(f"命令: python3 -c 'print(1+1)'")
    print(f"成功: {result['success']}")
    print(f"输出: {result['output']}")
    assert result['success'] == True, "Python 命令应该成功"
    assert "2" in result['output'], "输出应该包含 2"
    print("✓ 测试通过\n")

    print("=" * 60)
    print("测试 5: 命令超时处理")
    print("=" * 60)
    
    # 这个命令会休眠 60 秒，但应该在 30 秒超时
    # 为了加快测试，我们修改超时时间为 2 秒
    import subprocess
    original_run = subprocess.run
    
    def mock_run(*args, **kwargs):
        kwargs['timeout'] = 2
        return original_run(*args, **kwargs)
    
    subprocess.run = mock_run
    result = agent._execute_command("sleep 60")
    subprocess.run = original_run
    
    print(f"命令: sleep 60 (2秒超时)")
    print(f"成功: {result['success']}")
    print(f"输出: {result['output']}")
    assert result['success'] == False, "超时的命令应该失败"
    assert "超时" in result['output'], "输出应该包含超时信息"
    print("✓ 测试通过\n")

    print("=" * 60)
    print("所有测试通过！✓")
    print("=" * 60)


def test_tool_registration():
    """测试工具注册功能"""
    print("\n" + "=" * 60)
    print("测试: 工具注册")
    print("=" * 60)

    agent = SimpleAgent(api_key="test", base_url="", model="")
    tools = agent.tools
    
    print(f"已注册工具数量: {len(tools)}")
    assert len(tools) == 1, "应该注册 1 个工具"
    
    tool = tools[0]
    print(f"工具名称: {tool['function']['name']}")
    assert tool['function']['name'] == 'execute_command', "工具名称应该是 execute_command"
    
    print(f"工具描述: {tool['function']['description'][:50]}...")
    
    params = tool['function']['parameters']
    print(f"参数: {list(params['properties'].keys())}")
    assert 'command' in params['properties'], "应该包含 command 参数"
    assert 'command' in params['required'], "command 应该是必需参数"
    
    print("✓ 工具注册测试通过\n")


if __name__ == "__main__":
    print("\n简易 Agent Demo - 功能测试\n")
    
    try:
        test_tool_registration()
        test_execute_command()
        print("\n[成功] 所有测试通过！Agent Demo 基础功能正常。")
        print("\n下一步: 配置 DeepSeek API Key 并运行 agent_demo.py")
    except AssertionError as e:
        print(f"\n[失败] 测试未通过: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[错误] 测试过程中发生异常: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
