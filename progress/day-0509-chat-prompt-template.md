# 5.9 今日学习：对话模板ChatPromptTemplate

## 学习目标
1. 理解 ChatPromptTemplate 与 PromptTemplate 的区别
2. 掌握多角色消息模板的创建
3. 掌握 MessagesPlaceholder 的使用
4. 了解对话历史管理
5. 掌握模板的组合与嵌套

---

## 一、ChatPromptTemplate 简介

### 1.1 与 PromptTemplate 的区别

| 对比 | PromptTemplate | ChatPromptTemplate |
|------|---------------|-------------------|
| 输出 | 单个字符串 | 消息列表 |
| 适用 | 补全模型 | 对话模型（Chat） |
| 角色 | 无 | System/Human/AI |

```python
# PromptTemplate → 生成一个字符串
prompt = PromptTemplate.from_template("翻译：{text}")
# "翻译：Hello"

# ChatPromptTemplate → 生成消息列表
chat_prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个翻译助手"),
    ("human", "翻译：{text}")
])
# [SystemMessage("你是一个翻译助手"), HumanMessage("翻译：Hello")]
```

---

## 二、创建 ChatPromptTemplate

### 2.1 from_messages（最常用）
```python
from langchain_core.prompts import ChatPromptTemplate

# 使用元组格式 (role, content)
prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个{role}，用{style}风格回答问题。"),
    ("human", "{question}"),
])

messages = prompt.invoke({
    "role": "历史老师",
    "style": "幽默",
    "question": "秦始皇是谁？"
})
print(messages.to_messages())
# [SystemMessage("你是一个历史老师，用幽默风格回答问题。"),
#  HumanMessage("秦始皇是谁？")]
```

### 2.2 使用消息类
```python
from langchain_core.prompts import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
    AIMessagePromptTemplate,
)

prompt = ChatPromptTemplate.from_messages([
    SystemMessagePromptTemplate.from_template("你是{role}"),
    HumanMessagePromptTemplate.from_template("{question}"),
])
```

### 2.3 包含 AI 消息（模拟对话历史）
```python
prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个数学老师"),
    ("human", "1+1等于几？"),
    ("ai", "1+1等于2。"),
    ("human", "{follow_up}"),
])

messages = prompt.invoke({"follow_up": "那2+2呢？"})
# 包含了之前的对话作为上下文
```

---

## 三、MessagesPlaceholder

### 3.1 动态插入消息列表
MessagesPlaceholder 允许在模板中插入一个**消息列表**，常用于：
- 插入对话历史
- 插入 Few-shot 示例

```python
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage

prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个helpful assistant。"),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}"),
])

# 传入历史消息
messages = prompt.invoke({
    "history": [
        HumanMessage(content="我叫小明"),
        AIMessage(content="你好小明！"),
        HumanMessage(content="我喜欢Python"),
        AIMessage(content="Python是个好语言！"),
    ],
    "input": "你还记得我叫什么吗？"
})

for msg in messages.to_messages():
    print(f"{msg.type}: {msg.content}")
```

### 3.2 可选的 MessagesPlaceholder
```python
# optional=True：如果没传 history，不会报错
prompt = ChatPromptTemplate.from_messages([
    ("system", "你是助手"),
    MessagesPlaceholder(variable_name="history", optional=True),
    ("human", "{input}"),
])

# 没有历史也能用
messages = prompt.invoke({"input": "你好"})
```

---

## 四、Few-shot 对话模板

```python
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage

# 用对话消息作为 few-shot 示例
examples = [
    HumanMessage(content="开心"),
    AIMessage(content="happy"),
    HumanMessage(content="难过"),
    AIMessage(content="sad"),
]

prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个中英文情感词翻译器。用户输入中文，你输出对应英文。"),
    MessagesPlaceholder(variable_name="examples"),
    ("human", "{word}"),
])

chain = prompt | llm
result = chain.invoke({
    "examples": examples,
    "word": "愤怒"
})
print(result.content)  # angry
```

---

## 五、模板组合

### 5.1 拼接模板
```python
system_prompt = ChatPromptTemplate.from_messages([
    ("system", "你是{role}。"),
])

user_prompt = ChatPromptTemplate.from_messages([
    ("human", "{question}"),
])

# 用 + 拼接
full_prompt = system_prompt + user_prompt

messages = full_prompt.invoke({
    "role": "Python专家",
    "question": "什么是GIL？"
})
```

### 5.2 嵌套模板
```python
from langchain_core.prompts import PromptTemplate, ChatPromptTemplate

# 内层模板
analysis_template = PromptTemplate.from_template(
    "分析要求：{requirements}\n分析对象：{target}"
)

# 外层对话模板中使用
chat_prompt = ChatPromptTemplate.from_messages([
    ("system", "你是数据分析师"),
    ("human", "{analysis_request}"),
])

# 先格式化内层，再传入外层
inner = analysis_template.format(
    requirements="统计趋势",
    target="2024年销售数据"
)
messages = chat_prompt.invoke({"analysis_request": inner})
```

---

## 六、实用模板模式

### 6.1 角色扮演模板
```python
role_prompt = ChatPromptTemplate.from_messages([
    ("system", """你是{character}。
性格特点：{personality}
说话风格：{style}
请始终保持角色设定回答问题。"""),
    MessagesPlaceholder(variable_name="history", optional=True),
    ("human", "{input}"),
])

chain = role_prompt | llm
result = chain.invoke({
    "character": "孙悟空",
    "personality": "勇敢、幽默、有点急躁",
    "style": "口语化，偶尔蹦出几句文言文",
    "input": "你觉得现代社会怎么样？"
})
```

### 6.2 结构化分析模板
```python
analysis_prompt = ChatPromptTemplate.from_messages([
    ("system", """你是{domain}领域的专家分析师。
请按以下格式输出分析：
1. 概述
2. 优势
3. 劣势
4. 建议"""),
    ("human", "请分析：{topic}"),
])
```

### 6.3 多步骤任务模板
```python
task_prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个写作助手。"),
    ("human", """请完成以下任务：
主题：{topic}
要求：
- 字数：{word_count}字左右
- 风格：{style}
- 目标读者：{audience}

请开始写作："""),
])
```

---

## 七、保存与加载模板

```python
# 保存
prompt.save("my_prompt.json")
# 或
prompt.save("my_prompt.yaml")

# 加载
from langchain_core.prompts import load_prompt
loaded_prompt = load_prompt("my_prompt.json")
```

---

## 速查表

| 操作 | 代码 |
|------|------|
| 创建对话模板 | `ChatPromptTemplate.from_messages([...])` |
| 系统消息 | `("system", "内容{var}")` |
| 用户消息 | `("human", "内容{var}")` |
| AI消息 | `("ai", "内容")` |
| 消息占位符 | `MessagesPlaceholder(variable_name="history")` |
| 可选占位符 | `MessagesPlaceholder(..., optional=True)` |
| 填充变量 | `prompt.invoke({"var": "value"})` |
| 拼接模板 | `prompt1 + prompt2` |
| 串联模型 | `chain = prompt \| llm` |
