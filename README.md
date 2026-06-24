# 简易 Agent Demo

参考文章：[AGENT的诞生（一）：从0到0.1一个简易AGENT的诞生](https://www.cnblogs.com/ilovetech/p/20007413)

## 功能特性

1. **多轮上下文对话** - 保留历史对话和工具调用记录
2. **工具自主调用** - 模型可根据问题自主判断是否调用命令行工具
3. **工具结果回传** - 执行结果回传给模型，支撑模型生成最终回答
4. **工具调用限制** - 防止模型陷入调用死循环（默认最大5次）
5. **异常捕获** - 捕获工具执行过程中的异常，保证程序健壮性

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key

在 `agent_demo.py` 中修改 `API_KEY` 变量：

```python
API_KEY = "your-deepseek-api-key"  # 替换为你的 DeepSeek API Key
```

也可以运行时输入。

### 3. 运行程序

```bash
python agent_demo.py
```

## 使用说明

### 交互命令

- `/exit` 或 `/quit` - 退出程序
- `/clear` - 清空对话历史
- `/history` - 查看对话历史
- `/debug` - 切换调试模式

### 示例对话

```
你: 今天是什么日期？
Agent: [调用 execute_command 工具执行 date 命令]
今天是 2026年5月31日 星期日。

你: 昨天是星期几？
Agent: 昨天是星期六。

你: 当前目录有什么文件？
Agent: [调用 execute_command 工具执行 ls 命令]
当前目录有以下文件：
- agent_demo.py
- requirements.txt
- README.md
```

## 代码结构

```
agent-demo/
├── agent_demo.py      # 主程序
├── requirements.txt   # 依赖文件
└── README.md          # 说明文档
```

## 核心流程

```
用户输入
   │
   ▼
添加到对话历史
   │
   ▼
调用模型 (带工具定义)
   │
   ▼
模型决定是否调用工具？
   │
   ├── 否 ──► 返回最终回复
   │
   └── 是 ──► 执行工具
                │
                ▼
           工具结果回传
                │
                ▼
           添加到对话历史
                │
                ▼
           回到"调用模型"步骤
```

## 获取 API Key

1. 访问 [DeepSeek 开放平台](https://platform.deepseek.com/)
2. 注册账号并登录
3. 进入"API Keys"页面
4. 创建新的 API Key
5. 复制并保存 API Key

## 许可证

MIT License
