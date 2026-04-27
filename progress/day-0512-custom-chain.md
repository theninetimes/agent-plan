# 5.12 今日学习：自定义Chain、组件调用

## 学习目标
1. 掌握自定义 Runnable 组件
2. 掌握工具（Tool）的定义与使用
3. 了解 OutputParser 的自定义
4. 掌握回调（Callback）机制
5. 能构建包含工具调用的 Chain

---

## 一、自定义 Runnable

### 1.1 使用 RunnableLambda
```python
from langchain_core.runnables import RunnableLambda

# 简单函数
def word_count(text: str) -> dict:
    words = text.split()
    return {"text": text, "count": len(words), "chars": len(text)}

counter = RunnableLambda(word_count)
result = counter.invoke("Hello World from LangChain")
print(result)  # {'text': '...', 'count': 4, 'chars': 25}
```

### 1.2 使用 @chain 装饰器
```python
from langchain_core.runnables import chain

@chain
def process_text(input_dict: dict) -> str:
    """自定义处理逻辑"""
    text = input_dict["text"]
    mode = input_dict.get("mode", "upper")

    if mode == "upper":
        return text.upper()
    elif mode == "reverse":
        return text[::-1]
    else:
        return text

result = process_text.invoke({"text": "hello", "mode": "reverse"})
print(result)  # "olleh"
```

### 1.3 自定义 Runnable 类
```python
from langchain_core.runnables import Runnable
from typing import Any

class TextProcessor(Runnable):
    def __init__(self, prefix: str = "", suffix: str = ""):
        self.prefix = prefix
        self.suffix = suffix

    def invoke(self, input: Any, config=None) -> str:
        return f"{self.prefix}{input}{self.suffix}"

processor = TextProcessor(prefix="【", suffix="】")
result = processor.invoke("重要通知")
print(result)  # "【重要通知】"

# 可以在 chain 中使用
chain = prompt | llm | StrOutputParser() | processor
```

---

## 二、工具（Tools）

### 2.1 定义工具
```python
from langchain_core.tools import tool

@tool
def calculator(expression: str) -> str:
    """计算数学表达式。输入一个数学表达式字符串。"""
    try:
        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"计算错误: {e}"

@tool
def get_weather(city: str) -> str:
    """获取城市天气信息。输入城市名称。"""
    weather_data = {
        "北京": "晴天, 25°C",
        "上海": "多云, 22°C",
        "广州": "阵雨, 28°C",
    }
    return weather_data.get(city, f"未找到{city}的天气信息")

# 查看工具信息
print(calculator.name)         # "calculator"
print(calculator.description)  # "计算数学表达式..."
print(calculator.args_schema.schema())  # 参数结构
```

### 2.2 使用 StructuredTool
```python
from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field

class SearchInput(BaseModel):
    query: str = Field(description="搜索关键词")
    max_results: int = Field(default=5, description="最大结果数")

def search_func(query: str, max_results: int = 5) -> str:
    return f"搜索 '{query}' 的前{max_results}条结果..."

search_tool = StructuredTool.from_function(
    func=search_func,
    name="web_search",
    description="搜索互联网信息",
    args_schema=SearchInput,
)
```

### 2.3 模型绑定工具
```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini")

# 将工具绑定到模型
llm_with_tools = llm.bind_tools([calculator, get_weather])

# 模型会自动决定是否调用工具
response = llm_with_tools.invoke("北京今天天气怎么样？")
print(response.tool_calls)
# [{'name': 'get_weather', 'args': {'city': '北京'}, 'id': '...'}]
```

### 2.4 执行工具调用
```python
from langchain_core.messages import HumanMessage, ToolMessage

# 1. 发送问题
response = llm_with_tools.invoke("计算 123 * 456")

# 2. 如果模型要求调用工具
if response.tool_calls:
    tool_call = response.tool_calls[0]
    print(f"调用工具: {tool_call['name']}")
    print(f"参数: {tool_call['args']}")

    # 3. 执行工具
    tool_map = {"calculator": calculator, "get_weather": get_weather}
    tool_result = tool_map[tool_call['name']].invoke(tool_call['args'])

    # 4. 将结果返回给模型
    messages = [
        HumanMessage(content="计算 123 * 456"),
        response,  # AI的工具调用消息
        ToolMessage(content=tool_result, tool_call_id=tool_call['id']),
    ]

    # 5. 模型根据工具结果生成最终回答
    final_response = llm_with_tools.invoke(messages)
    print(final_response.content)
```

---

## 三、完整的工具调用 Chain

```python
from langchain_core.runnables import RunnableLambda, RunnablePassthrough

tools = [calculator, get_weather]
tool_map = {t.name: t for t in tools}

llm_with_tools = ChatOpenAI(model="gpt-4o-mini").bind_tools(tools)

def call_tools(ai_message):
    """执行模型请求的工具调用"""
    results = []
    for tool_call in ai_message.tool_calls:
        tool = tool_map[tool_call['name']]
        result = tool.invoke(tool_call['args'])
        results.append(ToolMessage(
            content=result,
            tool_call_id=tool_call['id']
        ))
    return results

def build_messages(input_dict):
    """构建消息列表"""
    return [HumanMessage(content=input_dict["question"])]

# 简化的工具调用 chain
chain = (
    RunnableLambda(build_messages)
    | llm_with_tools
    | RunnableLambda(call_tools)
)

result = chain.invoke({"question": "123 + 456 等于多少？"})
print(result)
```

---

## 四、自定义 OutputParser

```python
from langchain_core.output_parsers import BaseOutputParser
from typing import List

class BulletPointParser(BaseOutputParser[List[str]]):
    """将带编号的文本解析为列表"""

    def parse(self, text: str) -> List[str]:
        lines = text.strip().split("\n")
        items = []
        for line in lines:
            # 去掉编号 "1. ", "- ", "* " 等
            cleaned = line.strip()
            for prefix in ["- ", "* ", "• "]:
                if cleaned.startswith(prefix):
                    cleaned = cleaned[len(prefix):]
                    break
            # 去掉数字编号
            import re
            cleaned = re.sub(r'^\d+[\.\)]\s*', '', cleaned)
            if cleaned:
                items.append(cleaned)
        return items

    @property
    def _type(self) -> str:
        return "bullet_point_parser"

parser = BulletPointParser()
chain = (
    ChatPromptTemplate.from_template("列出{topic}的5个要点")
    | llm
    | parser
)

result = chain.invoke({"topic": "学习Python的建议"})
print(result)  # ['建议1', '建议2', ...]
print(type(result))  # <class 'list'>
```

---

## 五、回调（Callbacks）

### 5.1 使用内置回调
```python
from langchain_core.tracers import ConsoleCallbackHandler

# 打印每一步的详细信息
result = chain.invoke(
    {"topic": "AI"},
    config={"callbacks": [ConsoleCallbackHandler()]}
)
```

### 5.2 自定义回调
```python
from langchain_core.callbacks import BaseCallbackHandler

class MyCallback(BaseCallbackHandler):
    def on_llm_start(self, serialized, prompts, **kwargs):
        print(f"🚀 LLM开始: {prompts[0][:50]}...")

    def on_llm_end(self, response, **kwargs):
        print(f"✅ LLM完成: {response.generations[0][0].text[:50]}...")

    def on_chain_start(self, serialized, inputs, **kwargs):
        print(f"⛓️ Chain开始: {list(inputs.keys())}")

    def on_chain_end(self, outputs, **kwargs):
        print(f"⛓️ Chain完成")

    def on_tool_start(self, serialized, input_str, **kwargs):
        print(f"🔧 工具调用: {serialized.get('name', 'unknown')}")

result = chain.invoke(
    {"topic": "AI"},
    config={"callbacks": [MyCallback()]}
)
```

### 5.3 流式回调
```python
from langchain_core.callbacks import StreamingStdOutCallbackHandler

# 自动打印流式输出
llm = ChatOpenAI(
    model="gpt-4o-mini",
    streaming=True,
    callbacks=[StreamingStdOutCallbackHandler()]
)
```

---

## 六、实战：智能问答助手

```python
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

# 定义工具
@tool
def calculate(expression: str) -> str:
    """计算数学表达式"""
    return str(eval(expression))

@tool
def translate(text: str, target_lang: str) -> str:
    """翻译文本（模拟）"""
    return f"[{target_lang}翻译] {text}"

# 设置模型和工具
llm = ChatOpenAI(model="gpt-4o-mini")
tools = [calculate, translate]
llm_with_tools = llm.bind_tools(tools)
tool_map = {t.name: t for t in tools}

# 对话循环
def chat(question: str, history: list = None):
    if history is None:
        history = []

    messages = [
        {"role": "system", "content": "你是一个helpful assistant，可以计算和翻译。"},
    ] + history + [
        {"role": "user", "content": question}
    ]

    response = llm_with_tools.invoke(messages)

    # 如果需要工具调用
    while response.tool_calls:
        messages.append(response)
        for tc in response.tool_calls:
            result = tool_map[tc['name']].invoke(tc['args'])
            messages.append(ToolMessage(content=result, tool_call_id=tc['id']))
        response = llm_with_tools.invoke(messages)

    return response.content

# 使用
print(chat("计算 (15 + 27) * 3"))
print(chat("把'你好世界'翻译成英文"))
```

---

## 速查表

| 操作 | 代码 |
|------|------|
| 自定义函数 | `RunnableLambda(func)` |
| @chain装饰器 | `@chain def my_chain(input):` |
| 定义工具 | `@tool def my_tool(arg): ...` |
| 绑定工具 | `llm.bind_tools([tool1, tool2])` |
| 工具调用结果 | `response.tool_calls` |
| 自定义Parser | 继承 `BaseOutputParser` |
| 回调 | `config={"callbacks": [MyCallback()]}` |
| 错误回退 | `chain.with_fallbacks([backup])` |
