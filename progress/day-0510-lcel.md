# 5.10 今日学习：LCEL语法、基础Chain串联

## 学习目标
1. 理解 LCEL（LangChain Expression Language）的设计思想
2. 掌握管道运算符 `|` 的使用
3. 掌握 Runnable 接口的核心方法
4. 掌握 RunnablePassthrough 和 RunnableLambda
5. 掌握 RunnableParallel 并行执行
6. 能构建复杂的 Chain 串联

---

## 一、LCEL 简介

### 1.1 什么是 LCEL
LCEL（LangChain Expression Language）是 LangChain 的核心编排语法，用管道运算符 `|` 将组件串联。

```python
# 传统方式：手动调用每一步
formatted = prompt.format(topic="AI")
response = llm.invoke(formatted)
result = parser.parse(response.content)

# LCEL 方式：一行串联
chain = prompt | llm | parser
result = chain.invoke({"topic": "AI"})
```

### 1.2 LCEL 的优势
- **简洁**：管道语法直观
- **统一接口**：invoke/stream/batch/ainvoke 自动传播
- **流式支持**：中间步骤自动支持流式输出
- **并行**：自动并行化独立步骤
- **可观察**：每一步可追踪和调试

---

## 二、Runnable 接口

所有 LCEL 组件都实现了 Runnable 接口，拥有统一的方法：

```python
# 核心方法
runnable.invoke(input)          # 单次调用
runnable.batch([input1, ...])   # 批量调用
runnable.stream(input)          # 流式输出
await runnable.ainvoke(input)   # 异步调用
await runnable.abatch([...])    # 异步批量
async for chunk in runnable.astream(input):  # 异步流式
```

---

## 三、基础管道串联

### 3.1 最简单的 Chain
```python
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个{role}"),
    ("human", "{question}")
])
llm = ChatOpenAI(model="gpt-4o-mini")
parser = StrOutputParser()

# 串联：prompt → llm → parser
chain = prompt | llm | parser

# 调用
result = chain.invoke({
    "role": "Python专家",
    "question": "什么是装饰器？"
})
print(result)  # 纯字符串
```

### 3.2 数据流
```
{"role": "Python专家", "question": "什么是装饰器？"}
    ↓ prompt
[SystemMessage("你是一个Python专家"), HumanMessage("什么是装饰器？")]
    ↓ llm
AIMessage(content="装饰器是...")
    ↓ parser
"装饰器是..."
```

### 3.3 流式输出
```python
# 串联后自动支持流式
for chunk in chain.stream({"role": "Python专家", "question": "什么是GIL？"}):
    print(chunk, end="", flush=True)
```

---

## 四、RunnablePassthrough

### 4.1 透传输入
RunnablePassthrough 直接把输入传到下一步，不做任何处理。

```python
from langchain_core.runnables import RunnablePassthrough

# 单独使用
passthrough = RunnablePassthrough()
result = passthrough.invoke({"key": "value"})
print(result)  # {"key": "value"} 原样输出
```

### 4.2 配合 RunnableParallel
```python
from langchain_core.runnables import RunnablePassthrough, RunnableParallel

# 同时保留原始输入和处理结果
chain = RunnableParallel(
    original=RunnablePassthrough(),           # 保留原始输入
    upper=lambda x: x["text"].upper(),        # 转大写
    length=lambda x: len(x["text"]),          # 计算长度
)

result = chain.invoke({"text": "hello world"})
print(result)
# {'original': {'text': 'hello world'}, 'upper': 'HELLO WORLD', 'length': 11}
```

### 4.3 assign 方法
```python
# 在原始输入基础上添加新字段
chain = RunnablePassthrough.assign(
    word_count=lambda x: len(x["text"].split()),
    upper=lambda x: x["text"].upper()
)

result = chain.invoke({"text": "hello world"})
print(result)
# {'text': 'hello world', 'word_count': 2, 'upper': 'HELLO WORLD'}
```

---

## 五、RunnableLambda

将普通函数包装为 Runnable 组件：

```python
from langchain_core.runnables import RunnableLambda

# 包装普通函数
def add_greeting(text):
    return f"你好！{text}"

greeting_step = RunnableLambda(add_greeting)
result = greeting_step.invoke("欢迎学习LangChain")
print(result)  # "你好！欢迎学习LangChain"

# 在 chain 中使用
def format_output(text):
    return f"【回答】{text}\n【字数】{len(text)}"

chain = prompt | llm | StrOutputParser() | RunnableLambda(format_output)
result = chain.invoke({"role": "助手", "question": "什么是AI？"})
```

也可以直接用 lambda：
```python
chain = prompt | llm | StrOutputParser() | (lambda x: x.upper())
```

---

## 六、RunnableParallel

### 6.1 并行执行多个任务
```python
from langchain_core.runnables import RunnableParallel

prompt1 = ChatPromptTemplate.from_template("用一句话总结{topic}")
prompt2 = ChatPromptTemplate.from_template("列出{topic}的3个关键词")

chain1 = prompt1 | llm | StrOutputParser()
chain2 = prompt2 | llm | StrOutputParser()

# 并行执行
parallel_chain = RunnableParallel(
    summary=chain1,
    keywords=chain2,
)

result = parallel_chain.invoke({"topic": "机器学习"})
print(result["summary"])   # 一句话总结
print(result["keywords"])  # 3个关键词
```

### 6.2 作为数据预处理
```python
# 在调用 LLM 前，并行准备多个输入字段
setup = RunnableParallel(
    question=RunnablePassthrough(),
    context=lambda x: search_docs(x["question"]),  # 检索文档
)

prompt = ChatPromptTemplate.from_template(
    "根据以下上下文回答问题：\n{context}\n\n问题：{question}"
)

chain = setup | prompt | llm | StrOutputParser()
```

---

## 七、条件路由（RunnableBranch）

```python
from langchain_core.runnables import RunnableBranch

# 根据输入条件选择不同的处理链
branch = RunnableBranch(
    (lambda x: "代码" in x["question"], code_chain),       # 代码问题
    (lambda x: "翻译" in x["question"], translate_chain),   # 翻译问题
    default_chain,                                          # 默认
)

result = branch.invoke({"question": "帮我写一段Python代码"})
```

---

## 八、Chain 组合实战

### 8.1 多步骤处理
```python
# 步骤1：生成文章
# 步骤2：总结文章
# 步骤3：翻译总结

write_prompt = ChatPromptTemplate.from_template("写一篇关于{topic}的短文（100字）")
summarize_prompt = ChatPromptTemplate.from_template("用一句话总结：{text}")
translate_prompt = ChatPromptTemplate.from_template("翻译成英文：{text}")

chain = (
    write_prompt
    | llm
    | StrOutputParser()
    | {"text": RunnablePassthrough()}  # 重命名字段
    | summarize_prompt
    | llm
    | StrOutputParser()
    | {"text": RunnablePassthrough()}
    | translate_prompt
    | llm
    | StrOutputParser()
)

result = chain.invoke({"topic": "人工智能"})
```

### 8.2 带上下文的问答
```python
from langchain_core.runnables import RunnablePassthrough

template = """根据以下上下文回答问题。如果上下文中没有相关信息，请说"我不知道"。

上下文：{context}

问题：{question}

回答："""

prompt = ChatPromptTemplate.from_template(template)

# 模拟检索函数
def get_context(input_dict):
    docs = {
        "Python": "Python是一种高级编程语言，由Guido van Rossum创建。",
        "LangChain": "LangChain是一个用于开发LLM应用的框架。",
    }
    return docs.get(input_dict["topic"], "没有找到相关信息")

chain = (
    RunnablePassthrough.assign(context=RunnableLambda(get_context))
    | prompt
    | llm
    | StrOutputParser()
)

result = chain.invoke({"topic": "Python", "question": "Python是谁创建的？"})
```

---

## 九、调试与查看

```python
# 查看 chain 的结构
chain.get_graph().print_ascii()

# 查看输入输出 schema
print(chain.input_schema.schema())
print(chain.output_schema.schema())

# 使用 callbacks 追踪
from langchain_core.tracers import ConsoleCallbackHandler

result = chain.invoke(
    {"topic": "AI"},
    config={"callbacks": [ConsoleCallbackHandler()]}
)
```

---

## 速查表

| 组件 | 用途 | 示例 |
|------|------|------|
| `\|` | 管道串联 | `prompt \| llm \| parser` |
| `RunnablePassthrough` | 透传输入 | `RunnablePassthrough()` |
| `.assign()` | 添加字段 | `RunnablePassthrough.assign(key=fn)` |
| `RunnableLambda` | 包装函数 | `RunnableLambda(my_func)` |
| `RunnableParallel` | 并行执行 | `RunnableParallel(a=chain1, b=chain2)` |
| `RunnableBranch` | 条件路由 | `RunnableBranch((cond, chain), default)` |
| `.invoke()` | 单次调用 | `chain.invoke(input)` |
| `.stream()` | 流式输出 | `for c in chain.stream(input):` |
| `.batch()` | 批量调用 | `chain.batch([input1, input2])` |
