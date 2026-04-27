# 5.8 今日学习：PromptTemplate基础使用

## 学习目标
1. 理解 PromptTemplate 的作用
2. 掌握 PromptTemplate 的创建和使用
3. 掌握变量插值与部分填充
4. 了解 FewShotPromptTemplate
5. 掌握输出解析器（OutputParser）
6. 理解 Prompt + Model + OutputParser 的组合

---

## 一、为什么需要 PromptTemplate

### 1.1 硬编码 Prompt 的问题
```python
# 硬编码：每次改需求都要改代码
prompt = "请将以下英文翻译成中文：Hello World"

# 模板化：复用结构，只改变量
# "请将以下{source_lang}翻译成{target_lang}：{text}"
```

### 1.2 PromptTemplate 的好处
- **复用**：同一模板用于不同输入
- **验证**：自动检查是否提供了所有变量
- **组合**：多个模板可以嵌套组合
- **序列化**：可以保存和加载模板

---

## 二、PromptTemplate 基础

### 2.1 创建模板
```python
from langchain_core.prompts import PromptTemplate

# 方式1：from_template（自动推断变量）
prompt = PromptTemplate.from_template(
    "请将以下{source_lang}翻译成{target_lang}：{text}"
)
print(prompt.input_variables)  # ['source_lang', 'target_lang', 'text']

# 方式2：显式指定变量
prompt = PromptTemplate(
    input_variables=["source_lang", "target_lang", "text"],
    template="请将以下{source_lang}翻译成{target_lang}：{text}"
)

# 填充变量
result = prompt.format(source_lang="英文", target_lang="中文", text="Hello World")
print(result)
# "请将以下英文翻译成中文：Hello World"

# 也可以用 invoke
result = prompt.invoke({
    "source_lang": "英文",
    "target_lang": "中文",
    "text": "Hello World"
})
print(result.text)
```

### 2.2 与模型串联
```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini")
prompt = PromptTemplate.from_template("用一句话解释{concept}")

# 方式1：先格式化再调用
formatted = prompt.format(concept="量子计算")
response = llm.invoke(formatted)

# 方式2：用 LCEL 串联（推荐，后面详细讲）
chain = prompt | llm
response = chain.invoke({"concept": "量子计算"})
print(response.content)
```

---

## 三、部分填充（Partial）

```python
# 有些变量可以提前填充
prompt = PromptTemplate.from_template(
    "你是一个{role}。请回答：{question}"
)

# 提前填充 role
expert_prompt = prompt.partial(role="Python专家")

# 后续只需要填 question
result = expert_prompt.format(question="什么是装饰器？")
print(result)
# "你是一个Python专家。请回答：什么是装饰器？"

# 用函数动态生成部分变量
from datetime import datetime
prompt = PromptTemplate.from_template(
    "当前时间：{time}\n请回答：{question}"
)
prompt = prompt.partial(time=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))
```

---

## 四、FewShotPromptTemplate

### 4.1 基本使用
```python
from langchain_core.prompts import FewShotPromptTemplate, PromptTemplate

# 定义示例
examples = [
    {"input": "开心", "output": "happy"},
    {"input": "难过", "output": "sad"},
    {"input": "生气", "output": "angry"},
]

# 每个示例的格式
example_prompt = PromptTemplate.from_template(
    "中文：{input}\n英文：{output}"
)

# 组合成 FewShot 模板
few_shot_prompt = FewShotPromptTemplate(
    examples=examples,
    example_prompt=example_prompt,
    prefix="将中文情感词翻译成英文：",
    suffix="中文：{input}\n英文：",
    input_variables=["input"],
)

result = few_shot_prompt.format(input="兴奋")
print(result)
# 将中文情感词翻译成英文：
#
# 中文：开心
# 英文：happy
#
# 中文：难过
# 英文：sad
#
# 中文：生气
# 英文：angry
#
# 中文：兴奋
# 英文：
```

### 4.2 动态选择示例
```python
from langchain_core.example_selectors import SemanticSimilarityExampleSelector
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

# 根据输入语义相似度选择最相关的示例
example_selector = SemanticSimilarityExampleSelector.from_examples(
    examples,
    OpenAIEmbeddings(),
    FAISS,
    k=2  # 选2个最相关的
)

few_shot_prompt = FewShotPromptTemplate(
    example_selector=example_selector,
    example_prompt=example_prompt,
    prefix="将中文情感词翻译成英文：",
    suffix="中文：{input}\n英文：",
    input_variables=["input"],
)
```

---

## 五、输出解析器（OutputParser）

### 5.1 为什么需要输出解析
```
模型输出是纯文本字符串，但我们经常需要结构化数据：
  "北京的人口是2189万" → {"city": "北京", "population": 21890000}
```

### 5.2 StrOutputParser
```python
from langchain_core.output_parsers import StrOutputParser

parser = StrOutputParser()
# 将 AIMessage 转为纯字符串
chain = prompt | llm | parser
result = chain.invoke({"concept": "量子计算"})
print(type(result))  # <class 'str'>
print(result)         # 直接是字符串，不是 AIMessage
```

### 5.3 JsonOutputParser
```python
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field

# 定义期望的输出结构
class CityInfo(BaseModel):
    city: str = Field(description="城市名称")
    country: str = Field(description="所在国家")
    population: int = Field(description="人口数量")

parser = JsonOutputParser(pydantic_object=CityInfo)

prompt = PromptTemplate(
    template="提供{city}的信息。\n{format_instructions}",
    input_variables=["city"],
    partial_variables={"format_instructions": parser.get_format_instructions()}
)

chain = prompt | llm | parser
result = chain.invoke({"city": "北京"})
print(result)
# {'city': '北京', 'country': '中国', 'population': 21890000}
print(type(result))  # <class 'dict'>
```

### 5.4 CommaSeparatedListOutputParser
```python
from langchain_core.output_parsers import CommaSeparatedListOutputParser

parser = CommaSeparatedListOutputParser()
prompt = PromptTemplate(
    template="列出5种{category}。\n{format_instructions}",
    input_variables=["category"],
    partial_variables={"format_instructions": parser.get_format_instructions()}
)

chain = prompt | llm | parser
result = chain.invoke({"category": "水果"})
print(result)  # ['苹果', '香蕉', '橙子', '葡萄', '西瓜']
```

### 5.5 PydanticOutputParser
```python
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from typing import List

class BookReview(BaseModel):
    title: str = Field(description="书名")
    author: str = Field(description="作者")
    rating: float = Field(description="评分1-5")
    tags: List[str] = Field(description="标签列表")
    summary: str = Field(description="一句话总结")

parser = PydanticOutputParser(pydantic_object=BookReview)

prompt = PromptTemplate(
    template="为《{book}》写一个书评。\n{format_instructions}",
    input_variables=["book"],
    partial_variables={"format_instructions": parser.get_format_instructions()}
)

chain = prompt | llm | parser
result = chain.invoke({"book": "三体"})
print(result.title)    # 三体
print(result.rating)   # 4.8
print(result.tags)     # ['科幻', '刘慈欣', '硬科幻']
```

---

## 六、Prompt + Model + Parser 完整流程

```python
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field

# 1. 定义输出结构
class Sentiment(BaseModel):
    text: str = Field(description="原始文本")
    sentiment: str = Field(description="情感：positive/negative/neutral")
    confidence: float = Field(description="置信度0-1")
    reason: str = Field(description="判断理由")

# 2. 创建解析器
parser = JsonOutputParser(pydantic_object=Sentiment)

# 3. 创建 Prompt
prompt = PromptTemplate(
    template="分析以下文本的情感倾向：\n{text}\n\n{format_instructions}",
    input_variables=["text"],
    partial_variables={"format_instructions": parser.get_format_instructions()}
)

# 4. 创建模型
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# 5. 串联
chain = prompt | llm | parser

# 6. 调用
result = chain.invoke({"text": "这家餐厅的菜品非常美味，服务也很周到！"})
print(result)
```

---

## 速查表

| 操作 | 代码 |
|------|------|
| 创建模板 | `PromptTemplate.from_template("..{var}..")` |
| 填充变量 | `prompt.format(var="value")` |
| 部分填充 | `prompt.partial(var="value")` |
| Few-shot | `FewShotPromptTemplate(examples=..., example_prompt=...)` |
| 字符串解析 | `StrOutputParser()` |
| JSON解析 | `JsonOutputParser(pydantic_object=Model)` |
| 列表解析 | `CommaSeparatedListOutputParser()` |
| Pydantic解析 | `PydanticOutputParser(pydantic_object=Model)` |
| 串联 | `chain = prompt \| llm \| parser` |
