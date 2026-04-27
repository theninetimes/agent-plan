# 5.7 今日学习：LangChain框架介绍、环境搭建

## 学习目标
1. 理解 LangChain 是什么，解决什么问题
2. 掌握 LangChain 的核心概念和模块
3. 完成环境搭建和 API 配置
4. 能调用大模型完成基本对话
5. 了解 LangChain 的生态系统

---

## 一、LangChain 简介

### 1.1 什么是 LangChain
LangChain 是一个**大模型应用开发框架**，帮助开发者将 LLM 与外部工具、数据源、业务逻辑组合起来，构建实际应用。

```
没有 LangChain：
  用户 → 直接调API → 大模型 → 返回结果

有 LangChain：
  用户 → Prompt模板 → 大模型 → 输出解析 → 工具调用 → 记忆管理 → 最终结果
```

### 1.2 LangChain 解决的问题
- **Prompt 管理**：模板化、复用、组合
- **链式调用**：多步骤串联（先总结 → 再翻译 → 再格式化）
- **记忆管理**：多轮对话的上下文维护
- **工具集成**：搜索、数据库、API、代码执行
- **RAG**：检索增强生成，让模型基于外部知识回答
- **Agent**：让模型自主决定使用什么工具

### 1.3 LangChain 核心模块

| 模块 | 作用 |
|------|------|
| Model I/O | 模型输入输出（Prompt、LLM、OutputParser） |
| Chains | 链式调用，将多个步骤串联 |
| Memory | 对话记忆管理 |
| Retrieval | 检索（向量数据库、文档加载） |
| Agents | 智能体，自主选择工具 |
| Callbacks | 日志、监控、流式输出 |

### 1.4 LangChain 生态

```
langchain          核心库
langchain-core     基础抽象（LCEL、Runnable）
langchain-community 社区集成（各种第三方工具）
langchain-openai   OpenAI 集成
langchain-anthropic Anthropic/Claude 集成
langsmith          调试、监控、评估平台
langgraph          构建有状态的多Agent系统
```

---

## 二、环境搭建

### 2.1 安装
```bash
# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate

# 安装 LangChain
pip install langchain
pip install langchain-openai      # OpenAI 集成
pip install langchain-anthropic   # Claude 集成
pip install langchain-community   # 社区工具

# 可选
pip install python-dotenv         # 环境变量管理
```

### 2.2 API Key 配置

#### 方式1：环境变量
```bash
export OPENAI_API_KEY="sk-..."
export ANTHROPIC_API_KEY="sk-..."
```

#### 方式2：.env 文件（推荐）
```bash
# 创建 .env 文件
echo 'OPENAI_API_KEY=sk-...' > .env
echo 'ANTHROPIC_API_KEY=sk-...' >> .env
```

```python
# 代码中加载
from dotenv import load_dotenv
load_dotenv()
```

#### 方式3：代码中直接传入
```python
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(api_key="sk-...")
```

---

## 三、第一次调用大模型

### 3.1 使用 OpenAI
```python
from langchain_openai import ChatOpenAI

# 创建模型实例
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.7,     # 创造性（0=确定性，1=随机）
    max_tokens=500,      # 最大输出长度
)

# 简单调用
response = llm.invoke("请用一句话解释什么是机器学习")
print(response.content)
```

### 3.2 使用 Anthropic (Claude)
```python
from langchain_anthropic import ChatAnthropic

llm = ChatAnthropic(
    model="claude-sonnet-4-20250514",
    temperature=0.7,
    max_tokens=500,
)

response = llm.invoke("请用一句话解释什么是机器学习")
print(response.content)
```

### 3.3 消息类型
LangChain 使用消息对象来组织对话：

```python
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

messages = [
    SystemMessage(content="你是一个Python专家，回答简洁。"),
    HumanMessage(content="列表推导式怎么用？"),
]

response = llm.invoke(messages)
print(response.content)
# response 是一个 AIMessage 对象
print(type(response))  # <class 'langchain_core.messages.ai.AIMessage'>
```

### 3.4 消息类型说明

| 类型 | 作用 | 示例 |
|------|------|------|
| SystemMessage | 系统提示，设定角色和行为 | "你是一个翻译助手" |
| HumanMessage | 用户输入 | "把Hello翻译成中文" |
| AIMessage | 模型回复 | "你好" |

---

## 四、模型参数

### 4.1 常用参数
```python
llm = ChatOpenAI(
    model="gpt-4o-mini",    # 模型名称
    temperature=0.7,         # 0~2，越高越随机
    max_tokens=1000,         # 最大输出token数
    top_p=1.0,               # 核采样参数
    frequency_penalty=0.0,   # 频率惩罚，减少重复
    presence_penalty=0.0,    # 存在惩罚，鼓励新话题
    timeout=30,              # 超时时间（秒）
    max_retries=2,           # 最大重试次数
)
```

### 4.2 temperature 对比
```python
# 确定性回答（事实类问题）
llm_precise = ChatOpenAI(temperature=0)

# 创造性回答（写作、头脑风暴）
llm_creative = ChatOpenAI(temperature=1.0)

question = "写一个关于猫的句子"
print("temperature=0:", llm_precise.invoke(question).content)
print("temperature=1:", llm_creative.invoke(question).content)
```

---

## 五、流式输出（Streaming）

```python
# 流式输出：逐 token 返回，用户体验更好
for chunk in llm.stream("讲一个关于程序员的笑话"):
    print(chunk.content, end="", flush=True)
print()
```

---

## 六、批量调用

```python
# 批量处理多个请求
messages_list = [
    "什么是Python？",
    "什么是JavaScript？",
    "什么是Rust？",
]

responses = llm.batch(messages_list)
for msg, resp in zip(messages_list, responses):
    print(f"问: {msg}")
    print(f"答: {resp.content[:50]}...")
    print()
```

---

## 七、异步调用

```python
import asyncio

async def main():
    # 异步调用
    response = await llm.ainvoke("什么是异步编程？")
    print(response.content)

    # 异步流式
    async for chunk in llm.astream("讲一个笑话"):
        print(chunk.content, end="", flush=True)

asyncio.run(main())
```

---

## 八、多模型切换

```python
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic

# 统一接口，轻松切换模型
def get_llm(provider="openai"):
    if provider == "openai":
        return ChatOpenAI(model="gpt-4o-mini")
    elif provider == "anthropic":
        return ChatAnthropic(model="claude-sonnet-4-20250514")

llm = get_llm("openai")
response = llm.invoke("你好")
print(response.content)

# 切换到 Claude，代码不用改
llm = get_llm("anthropic")
response = llm.invoke("你好")
print(response.content)
```

---

## 速查表

| 操作 | 代码 |
|------|------|
| 安装 | `pip install langchain langchain-openai` |
| 创建模型 | `ChatOpenAI(model="gpt-4o-mini")` |
| 简单调用 | `llm.invoke("问题")` |
| 消息调用 | `llm.invoke([SystemMessage(...), HumanMessage(...)])` |
| 流式输出 | `for chunk in llm.stream("问题"):` |
| 批量调用 | `llm.batch(["问题1", "问题2"])` |
| 异步调用 | `await llm.ainvoke("问题")` |
| 获取内容 | `response.content` |
