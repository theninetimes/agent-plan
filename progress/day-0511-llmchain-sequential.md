# 5.11 今日学习：LLMChain、SequentialChain实战

## 学习目标
1. 掌握 LLMChain 的使用（Legacy，了解即可）
2. 掌握 LCEL 方式实现等价功能
3. 掌握顺序链（Sequential）的构建
4. 掌握多步骤任务的数据传递
5. 能构建实际的多步骤应用

---

## 一、LLMChain（Legacy）

> 注意：LLMChain 是旧版 API，新版推荐用 LCEL。但很多教程和代码仍在用，需要了解。

### 1.1 旧版写法
```python
from langchain.chains import LLMChain
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

llm = ChatOpenAI(model="gpt-4o-mini")
prompt = ChatPromptTemplate.from_template("用一句话解释{concept}")

# 旧版 LLMChain
chain = LLMChain(llm=llm, prompt=prompt)
result = chain.invoke({"concept": "量子计算"})
print(result["text"])
```

### 1.2 LCEL 等价写法（推荐）
```python
from langchain_core.output_parsers import StrOutputParser

chain = prompt | llm | StrOutputParser()
result = chain.invoke({"concept": "量子计算"})
print(result)  # 直接是字符串
```

---

## 二、顺序链基础

### 2.1 简单串联
```python
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda

llm = ChatOpenAI(model="gpt-4o-mini")
parser = StrOutputParser()

# 步骤1：生成故事
step1 = ChatPromptTemplate.from_template("写一个关于{topic}的短故事（50字）") | llm | parser

# 步骤2：翻译故事
step2 = ChatPromptTemplate.from_template("将以下中文翻译成英文：\n{story}") | llm | parser

# 串联
chain = step1 | (lambda story: {"story": story}) | step2

result = chain.invoke({"topic": "太空探险"})
print(result)
```

### 2.2 使用 assign 传递数据
```python
from langchain_core.runnables import RunnablePassthrough

# 步骤1：生成摘要
summarize = ChatPromptTemplate.from_template("总结以下文本（一句话）：\n{text}") | llm | parser

# 步骤2：情感分析
analyze = ChatPromptTemplate.from_template("分析以下文本的情感倾向：\n{text}") | llm | parser

# 步骤3：生成标题
title = ChatPromptTemplate.from_template("为以下内容起一个标题：\n{summary}") | llm | parser

# 串联：保留中间结果
chain = (
    RunnablePassthrough.assign(summary=summarize)
    | RunnablePassthrough.assign(sentiment=analyze)
    | RunnablePassthrough.assign(title=title)
)

result = chain.invoke({"text": "今天天气很好，我在公园散步，心情非常愉快。"})
print(f"原文: {result['text']}")
print(f"摘要: {result['summary']}")
print(f"情感: {result['sentiment']}")
print(f"标题: {result['title']}")
```

---

## 三、SequentialChain（Legacy）

### 3.1 旧版 SequentialChain
```python
from langchain.chains import SequentialChain, LLMChain

# 步骤1
prompt1 = ChatPromptTemplate.from_template("写一首关于{topic}的诗")
chain1 = LLMChain(llm=llm, prompt=prompt1, output_key="poem")

# 步骤2
prompt2 = ChatPromptTemplate.from_template("将以下诗翻译成英文：\n{poem}")
chain2 = LLMChain(llm=llm, prompt=prompt2, output_key="translation")

# 步骤3
prompt3 = ChatPromptTemplate.from_template("为以下诗写一段赏析：\n{poem}")
chain3 = LLMChain(llm=llm, prompt=prompt3, output_key="analysis")

# 组合
seq_chain = SequentialChain(
    chains=[chain1, chain2, chain3],
    input_variables=["topic"],
    output_variables=["poem", "translation", "analysis"]
)

result = seq_chain.invoke({"topic": "春天"})
```

### 3.2 LCEL 等价写法
```python
poem_chain = ChatPromptTemplate.from_template("写一首关于{topic}的诗") | llm | parser
translate_chain = ChatPromptTemplate.from_template("翻译成英文：\n{poem}") | llm | parser
analysis_chain = ChatPromptTemplate.from_template("写一段赏析：\n{poem}") | llm | parser

chain = (
    RunnablePassthrough.assign(poem=poem_chain)
    | RunnablePassthrough.assign(
        translation=translate_chain,
        analysis=analysis_chain  # translation 和 analysis 可以并行！
    )
)

result = chain.invoke({"topic": "春天"})
```

---

## 四、实战案例

### 4.1 文章生成流水线
```python
# 1. 生成大纲 → 2. 根据大纲写文章 → 3. 总结 → 4. 提取关键词

outline_chain = (
    ChatPromptTemplate.from_template(
        "为主题"{topic}"生成一个文章大纲（3个要点）"
    ) | llm | parser
)

article_chain = (
    ChatPromptTemplate.from_template(
        "根据以下大纲写一篇短文（200字）：\n{outline}"
    ) | llm | parser
)

summary_chain = (
    ChatPromptTemplate.from_template(
        "用一句话总结：\n{article}"
    ) | llm | parser
)

keywords_chain = (
    ChatPromptTemplate.from_template(
        "提取3个关键词（逗号分隔）：\n{article}"
    ) | llm | parser
)

# 完整流水线
pipeline = (
    RunnablePassthrough.assign(outline=outline_chain)
    | RunnablePassthrough.assign(article=article_chain)
    | RunnablePassthrough.assign(
        summary=summary_chain,
        keywords=keywords_chain
    )
)

result = pipeline.invoke({"topic": "人工智能的未来"})
for key in ["topic", "outline", "article", "summary", "keywords"]:
    print(f"\n{'='*20} {key} {'='*20}")
    print(result[key])
```

### 4.2 代码生成与审查
```python
# 1. 生成代码 → 2. 审查代码 → 3. 改进建议

generate = (
    ChatPromptTemplate.from_messages([
        ("system", "你是Python专家，只输出代码，不要解释。"),
        ("human", "实现：{requirement}")
    ]) | llm | parser
)

review = (
    ChatPromptTemplate.from_messages([
        ("system", "你是代码审查专家。"),
        ("human", "审查以下代码，列出问题：\n```python\n{code}\n```")
    ]) | llm | parser
)

improve = (
    ChatPromptTemplate.from_messages([
        ("system", "你是Python专家。"),
        ("human", "原始代码：\n{code}\n\n审查意见：\n{review}\n\n请改进代码：")
    ]) | llm | parser
)

chain = (
    RunnablePassthrough.assign(code=generate)
    | RunnablePassthrough.assign(review=review)
    | RunnablePassthrough.assign(improved_code=improve)
)

result = chain.invoke({"requirement": "快速排序算法"})
```

### 4.3 多语言翻译
```python
from langchain_core.runnables import RunnableParallel

def make_translate_chain(language):
    return (
        ChatPromptTemplate.from_template(f"翻译成{language}：\n{{text}}")
        | llm | parser
    )

# 并行翻译成多种语言
multi_translate = RunnableParallel(
    english=make_translate_chain("英文"),
    japanese=make_translate_chain("日文"),
    korean=make_translate_chain("韩文"),
    french=make_translate_chain("法文"),
)

result = multi_translate.invoke({"text": "人工智能正在改变世界"})
for lang, translation in result.items():
    print(f"{lang}: {translation}")
```

---

## 五、错误处理

### 5.1 with_fallbacks
```python
# 主模型失败时切换到备用模型
main_llm = ChatOpenAI(model="gpt-4o")
fallback_llm = ChatOpenAI(model="gpt-4o-mini")

llm_with_fallback = main_llm.with_fallbacks([fallback_llm])

chain = prompt | llm_with_fallback | parser
```

### 5.2 with_retry
```python
# 自动重试
chain_with_retry = chain.with_retry(
    stop_after_attempt=3,       # 最多重试3次
    wait_exponential_jitter=True # 指数退避
)
```

---

## 六、配置与运行时参数

```python
# 使用 configurable 动态切换模型
from langchain_core.runnables import ConfigurableField

llm = ChatOpenAI(model="gpt-4o-mini").configurable_fields(
    model_name=ConfigurableField(id="model")
)

chain = prompt | llm | parser

# 默认使用 gpt-4o-mini
result = chain.invoke({"topic": "AI"})

# 运行时切换模型
result = chain.invoke(
    {"topic": "AI"},
    config={"configurable": {"model": "gpt-4o"}}
)
```

---

## 速查表

| 模式 | 代码 |
|------|------|
| 简单串联 | `prompt \| llm \| parser` |
| 传递中间结果 | `RunnablePassthrough.assign(key=chain)` |
| 字段重命名 | `lambda x: {"new_key": x}` |
| 并行执行 | `RunnableParallel(a=chain1, b=chain2)` |
| 错误回退 | `llm.with_fallbacks([backup_llm])` |
| 自动重试 | `chain.with_retry(stop_after_attempt=3)` |
| 流式输出 | `for chunk in chain.stream(input):` |
