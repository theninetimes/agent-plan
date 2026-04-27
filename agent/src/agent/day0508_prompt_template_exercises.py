"""
5.8 PromptTemplate基础使用 - 练习题
"""

# 练习1：基础模板创建与使用
def exercise1():
    """
    任务：
    1. 创建一个翻译模板，支持源语言、目标语言、文本三个变量
    2. 用 format 和 invoke 两种方式填充变量
    3. 打印 input_variables 查看模板变量
    """
    from langchain_core.prompts import PromptTemplate

    # 方式1：from_template
    prompt = PromptTemplate.from_template(
        "请将以下{source_lang}翻译成{target_lang}：\n{text}"
    )
    print("模板变量:", prompt.input_variables)

    # format 方式
    result = prompt.format(
        source_lang="中文",
        target_lang="英文",
        text="你好世界"
    )
    print("format结果:", result)

    # invoke 方式
    result = prompt.invoke({
        "source_lang": "英文",
        "target_lang": "日文",
        "text": "Hello World"
    })
    print("invoke结果:", result.text)

    # 方式2：显式指定变量
    prompt2 = PromptTemplate(
        input_variables=["name", "age"],
        template="我叫{name}，今年{age}岁。"
    )
    print("显式模板:", prompt2.format(name="小明", age="20"))


# 练习2：部分填充（Partial）
def exercise2():
    """
    任务：
    1. 创建一个带角色和问题的模板
    2. 使用 partial 预先填充角色
    3. 使用函数动态生成部分变量（如当前时间）
    """
    from langchain_core.prompts import PromptTemplate
    from datetime import datetime

    # 基础模板
    prompt = PromptTemplate.from_template(
        "你是一个{role}。当前时间：{time}\n请回答：{question}"
    )

    # 预填充角色
    python_expert = prompt.partial(role="Python专家")
    print("Python专家模板变量:", python_expert.input_variables)

    # 动态时间
    prompt_with_time = python_expert.partial(
        time=lambda: datetime.now().strftime("%Y-%m-%d %H:%M")
    )
    print("剩余变量:", prompt_with_time.input_variables)

    result = prompt_with_time.format(question="什么是GIL？")
    print("最终结果:\n", result)


# 练习3：FewShotPromptTemplate
def exercise3():
    """
    任务：
    1. 创建一个情感分析的 few-shot 模板
    2. 提供3个示例（正面、负面、中性）
    3. 用模板分析新文本的情感
    """
    from langchain_core.prompts import FewShotPromptTemplate, PromptTemplate

    # 示例数据
    examples = [
        {"text": "这部电影太棒了，演员演技精湛！", "sentiment": "正面"},
        {"text": "服务态度很差，等了一个小时。", "sentiment": "负面"},
        {"text": "今天是星期三，天气一般。", "sentiment": "中性"},
    ]

    # 每个示例的格式
    example_prompt = PromptTemplate.from_template(
        "文本：{text}\n情感：{sentiment}"
    )

    # 组合
    few_shot = FewShotPromptTemplate(
        examples=examples,
        example_prompt=example_prompt,
        prefix="分析以下文本的情感倾向（正面/负面/中性）：",
        suffix="文本：{text}\n情感：",
        input_variables=["text"],
    )

    # 测试
    test_texts = [
        "这家餐厅的菜品非常美味！",
        "快递又丢了，太气人了。",
        "明天有一个会议。",
    ]

    for text in test_texts:
        result = few_shot.format(text=text)
        print(f"\n{'='*40}")
        print(result)


# 练习4：OutputParser 实战
def exercise4():
    """
    任务：
    1. 使用 JsonOutputParser 解析城市信息
    2. 使用 CommaSeparatedListOutputParser 解析列表
    3. 使用 PydanticOutputParser 解析书评
    """
    from langchain_core.output_parsers import JsonOutputParser
    from langchain_core.output_parsers import CommaSeparatedListOutputParser
    from langchain_core.prompts import PromptTemplate
    from pydantic import BaseModel, Field
    from typing import List

    # 1. JSON解析器
    class CityInfo(BaseModel):
        name: str = Field(description="城市名称")
        country: str = Field(description="所在国家")
        population: int = Field(description="人口（万）")
        famous_for: str = Field(description="著名景点或特色")

    json_parser = JsonOutputParser(pydantic_object=CityInfo)
    print("JSON格式指令:")
    print(json_parser.get_format_instructions()[:200])

    json_prompt = PromptTemplate(
        template="提供{city}的基本信息。\n{format_instructions}",
        input_variables=["city"],
        partial_variables={"format_instructions": json_parser.get_format_instructions()}
    )
    print("\n填充后的Prompt:")
    print(json_prompt.format(city="北京")[:300])

    # 2. 列表解析器
    list_parser = CommaSeparatedListOutputParser()
    list_prompt = PromptTemplate(
        template="列出5种{category}。\n{format_instructions}",
        input_variables=["category"],
        partial_variables={"format_instructions": list_parser.get_format_instructions()}
    )
    print("\n\n列表Prompt:")
    print(list_prompt.format(category="编程语言"))

    # 3. Pydantic解析器（仅展示模板构建）
    from langchain_core.output_parsers import PydanticOutputParser

    class MovieReview(BaseModel):
        title: str = Field(description="电影名称")
        director: str = Field(description="导演")
        rating: float = Field(description="评分1-10")
        genres: List[str] = Field(description="类型标签")
        summary: str = Field(description="一句话评价")

    pydantic_parser = PydanticOutputParser(pydantic_object=MovieReview)
    pydantic_prompt = PromptTemplate(
        template="为电影《{movie}》写一个评价。\n{format_instructions}",
        input_variables=["movie"],
        partial_variables={"format_instructions": pydantic_parser.get_format_instructions()}
    )
    print("\n\nPydantic Prompt:")
    print(pydantic_prompt.format(movie="星际穿越")[:400])


# 练习5：完整的 Prompt + Model + Parser 流水线
def exercise5():
    """
    任务：
    1. 定义一个产品分析的 Pydantic 模型
    2. 创建对应的 OutputParser 和 PromptTemplate
    3. 串联成完整的 chain 并调用
    """
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import PromptTemplate
    from langchain_core.output_parsers import JsonOutputParser
    from pydantic import BaseModel, Field
    from typing import List

    # 定义输出结构
    class ProductAnalysis(BaseModel):
        product: str = Field(description="产品名称")
        category: str = Field(description="产品类别")
        strengths: List[str] = Field(description="优势列表")
        weaknesses: List[str] = Field(description="劣势列表")
        target_audience: str = Field(description="目标用户群")
        rating: float = Field(description="综合评分1-10")

    # 创建解析器
    parser = JsonOutputParser(pydantic_object=ProductAnalysis)

    # 创建模板
    prompt = PromptTemplate(
        template="请分析以下产品：{product}\n\n{format_instructions}",
        input_variables=["product"],
        partial_variables={"format_instructions": parser.get_format_instructions()}
    )

    # 串联
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    chain = prompt | llm | parser

    # 调用
    result = chain.invoke({"product": "iPhone 15 Pro"})
    print("产品分析结果:")
    for key, value in result.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    print("请取消注释要运行的练习：")
    # exercise1()
    # exercise2()
    # exercise3()
    # exercise4()
    # exercise5()
