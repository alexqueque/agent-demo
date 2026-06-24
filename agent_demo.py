#!/usr/bin/env python3
"""
简易 Agent Demo - Agent的诞生（二）：让模型开始调用工具
参考: https://www.cnblogs.com/ilovetech/p/20191217

功能:
1. 支持上下文记忆的多轮对话
2. 模型可自主根据任务需求判断是否调用工具
3. 工具执行结果可回传给模型，纳入上下文继续推理
4. 完整的工具调用链路：暴露工具 → 识别调用 → 执行工具 → 回填结果 → 循环控制
"""

import json
import subprocess
import sys
import os
from typing import List, Dict, Any, Optional
from openai import OpenAI
from datetime import datetime


# ============ 配置区域 ============
# DeepSeek API 配置 (OpenAI SDK 兼容)
# 优先级: 环境变量 > 代码中的默认值
api_key_env = os.getenv("DEEPSEEK_API_KEY", "")
BASE_URL = "https://api.deepseek.com"
MODEL_NAME = "deepseek-chat"

# 工具调用限制
MAX_TOOL_CALLS_PER_TURN = 5  # 单轮最大工具调用次数

# 调试模式
debug_mode = True
# ==================================


def error_result(error_code: str, error_message: str) -> str:
    """生成工具执行错误的标准返回格式"""
    return json.dumps({
        "error": error_code,
        "message": error_message
    }, ensure_ascii=False)


class SimpleAgent:
    """简易 Agent 实现 - 按照文章内容实现完整的工具调用链路"""

    def __init__(self, api_key: str, base_url: str, model: str, debug: bool = True):
        """初始化 Agent"""
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model
        self.conversation_history: List[Dict[str, Any]] = []
        self.tools = self._register_tools()
        self.debug = debug  # 调试模式

    def _register_tools(self) -> List[Dict[str, Any]]:
        """
        注册可用工具 - 按照文章建议，提供清晰的结构化描述清单
        包含：工具名称、功能描述、参数定义三个核心要素
        """
        return [
            {
                "type": "function",
                "function": {
                    "name": "get_system_date",
                    "description": "获取系统当前日期和时间，格式为 yyyy-MM-dd HH:mm:ss。",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "execute_command",
                    "description": "执行命令行命令（Windows PowerShell 或 Linux/Mac shell）。"
                                  "可用于查询系统信息、执行系统命令等。",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "command": {
                                "type": "string",
                                "description": "要执行的命令行命令，例如：date、ls、pwd 等"
                            }
                        },
                        "required": ["command"]
                    }
                }
            }
        ]

    def _get_system_date(self) -> str:
        """
        工具函数：获取系统当前日期和时间
        返回格式化的日期时间字符串
        """
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return current_time

    def _execute_command(self, command: str) -> str:
        """
        执行命令行命令并返回结果

        Args:
            command: 要执行的命令

        Returns:
            命令执行结果的字符串
        """
        try:
            # 根据操作系统选择 shell
            import platform
            system = platform.system()

            if system == "Windows":
                shell = True
                cmd = command
            else:
                # macOS/Linux 使用 bash
                shell = True
                cmd = command

            if self.debug:
                print(f"\n[DEBUG] 执行命令: {command}")

            # 执行命令，捕获 stdout 和 stderr
            result = subprocess.run(
                cmd,
                shell=shell,
                capture_output=True,
                text=True,
                timeout=30  # 30秒超时
            )

            # 收集输出
            output = ""
            if result.stdout:
                output += result.stdout
            if result.stderr:
                output += f"\n[STDERR]\n{result.stderr}"

            if not output.strip():
                output = "[命令执行成功，无输出]"

            return output.strip()

        except subprocess.TimeoutExpired:
            return "[命令执行超时]"
        except Exception as e:
            return f"[命令执行异常: {str(e)}]"

    def _execute_tool_call(self, tool_call) -> str:
        """
        执行单个工具调用
        
        Args:
            tool_call: 模型返回的工具调用对象
            
        Returns:
            工具执行结果的字符串
        """
        function_name = tool_call.function.name
        function_args = json.loads(tool_call.function.arguments or "{}")
        
        if self.debug:
            print(f"\n[DEBUG] 调用工具: {function_name}")
            print(f"[DEBUG] 参数: {function_args}")

        # 执行对应的工具函数
        if function_name == "get_system_date":
            result = self._get_system_date()
            return result
        
        elif function_name == "execute_command":
            command = function_args.get("command", "")
            result = self._execute_command(command)
            return result
        
        else:
            return error_result(
                "UNKNOWN_TOOL",
                f"未知的工具: {function_name}"
            )

    def _print_debug(self, title: str, content: Any):
        """打印调试信息"""
        if self.debug:
            print(f"\n[DEBUG] {title}:")
            if isinstance(content, (dict, list)):
                print(json.dumps(content, ensure_ascii=False, indent=2))
            else:
                print(content)

    def chat(self, user_input: str) -> str:
        """
        处理用户输入，执行完整的 Agent 对话流程
        按照文章的完整链路实现

        Args:
            user_input: 用户输入的文本

        Returns:
            模型的最终回复
        """
        # 1. 将用户输入添加到对话历史
        self.conversation_history.append({
            "role": "user",
            "content": user_input
        })

        # 2. 初始化工具调用计数
        tool_call_count = 0
        tool_limit_reached = False

        # 3. 开始对话-工具调用循环（完整链路）
        while True:
            # 调用模型API
            self._print_debug("对话历史", self.conversation_history)

            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=self.conversation_history,
                    tools=self.tools,
                    tool_choice="auto",  # 让模型自主决定是否调用工具
                    stream=False,
                )
            except Exception as e:
                error_msg = f"模型调用失败: {str(e)}"
                print(f"\n[错误] {error_msg}")
                return error_msg

            # 获取模型返回的finish_reason和消息
            finish_reason = response.choices[0].finish_reason
            assistant_message = response.choices[0].message
            
            self._print_debug("模型回复", {
                "finish_reason": finish_reason,
                "content": assistant_message.content,
                "tool_calls": [tc.function.name for tc in (assistant_message.tool_calls or [])]
            })

            # 4. 识别调用：判断是普通回答还是工具调用请求
            # 按照文章建议，通过 finish_reason 和 tool_calls 判断
            if finish_reason == 'stop' or not assistant_message.tool_calls:
                # 模型返回的是最终回答
                final_content = assistant_message.content or ""
                self.conversation_history.append({
                    "role": "assistant",
                    "content": final_content
                })
                print(f"\nAI > {final_content}")
                return final_content

            # 5. 将助手的回复（包含工具调用）添加到历史
            assistant_msg_dict = {
                "role": "assistant",
                "content": assistant_message.content or "",
                "tool_calls": []
            }
            
            for tc in assistant_message.tool_calls:
                assistant_msg_dict["tool_calls"].append({
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                })
            
            self.conversation_history.append(assistant_msg_dict)

            # 6. 处理每个工具调用请求
            for tool_call in assistant_message.tool_calls:
                # 检查是否达到工具调用上限
                if tool_call_count >= MAX_TOOL_CALLS_PER_TURN:
                    tool_limit_reached = True
                    # 按照文章建议，返回错误提示给模型
                    self.conversation_history.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": error_result(
                            "TOOL_CALL_LIMIT_EXCEEDED",
                            "超过工具最大调用次数，请根据已有信息直接回答问题。"
                        )
                    })
                    continue

                # 执行工具调用
                tool_result = self._execute_tool_call(tool_call)
                tool_call_count += 1
                
                if self.debug:
                    print(f"\n[DEBUG] 工具执行结果: {tool_result[:200]}...")

                # 7. 结果回填：把工具执行结果返回给模型继续推理
                # 按照文章建议，使用 tool_call_id 对应回填
                self.conversation_history.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_result
                })

            # 8. 如果已达调用上限，让模型给出最终回复
            if tool_limit_reached:
                print(f"\n[提示] 本轮工具调用已达到上限 ({MAX_TOOL_CALLS_PER_TURN})，正在生成最终回复...")
                break

        # 9. 生成最终回复（当达到工具调用上限时）
        try:
            final_response = self.client.chat.completions.create(
                model=self.model,
                messages=self.conversation_history,
            )
            final_message = final_response.choices[0].message.content
            self.conversation_history.append({
                "role": "assistant",
                "content": final_message
            })
            print(f"\nAI > {final_message}")
            return final_message or ""
        except Exception as e:
            error_msg = f"生成最终回复失败: {str(e)}"
            print(f"\n[错误] {error_msg}")
            return error_msg

    def clear_history(self):
        """清空对话历史"""
        self.conversation_history = []
        print("\n[系统] 对话历史已清空")

    def print_history(self):
        """打印对话历史"""
        print("\n========== 对话历史 ==========")
        for i, msg in enumerate(self.conversation_history):
            role = msg.get("role", "unknown")
            content = msg.get("content", "")
            if role == "tool":
                print(f"[{i+1}] Tool ({msg.get('name', '')}): {content[:200]}...")
            else:
                print(f"[{i+1}] {role.upper()}: {content[:200]}...")
        print("==============================\n")


def main():
    """主函数 - 交互式对话循环"""
    print("=" * 60)
    print("      简易 Agent Demo")
    print("   Agent的诞生（二）：让模型开始调用工具")
    print("  支持多轮对话 & 命令行工具调用")
    print("=" * 60)
    print("\n提示:")
    print("  - 输入 /exit 或 /quit 退出程序")
    print("  - 输入 /clear 清空对话历史")
    print("  - 输入 /history 查看对话历史")
    print("  - 输入 /debug 切换调试模式")
    print("  - 输入 /test 测试工具调用功能")
    print("=" * 60)

    # 检查 API Key 配置
    current_api_key = api_key_env
    if current_api_key == "your-deepseek-api-key":
        print("\n[警告] 请先在代码中配置你的 DeepSeek API Key！")
        print("修改 api_key_env 变量为你的实际 API Key\n")
        api_key = input("或者现在输入你的 API Key (留空跳过): ").strip()
        if api_key:
            current_api_key = api_key
        else:
            print("[错误] 未配置 API Key，程序退出")
            return

    # 创建 Agent
    agent = SimpleAgent(current_api_key, BASE_URL, MODEL_NAME, debug=debug_mode)

    # 交互式对话循环
    while True:
        try:
            user_input = input("\n你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n[系统] 程序退出")
            break

        if not user_input:
            continue

        # 处理命令
        if user_input.lower() in ["/exit", "/quit", "退出"]:
            print("\n[系统] 再见！")
            break
        elif user_input.lower() == "/clear":
            agent.clear_history()
            continue
        elif user_input.lower() == "/history":
            agent.print_history()
            continue
        elif user_input.lower() == "/debug":
            agent.debug = not agent.debug
            print(f"\n[系统] 调试模式: {'开启' if agent.debug else '关闭'}")
            continue
        elif user_input.lower() == "/test":
            # 测试工具调用功能
            print("\n[测试] 测试工具调用功能...")
            test_result = agent.chat("请告诉我现在的日期和时间")
            continue

        # 发送消息给 Agent
        print("\nAgent 正在思考...", flush=True)
        response = agent.chat(user_input)


if __name__ == "__main__":
    main()
