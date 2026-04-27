"""
5.10 LCEL语法、基础Chain串联 - 练习题
"""

# 练习1：基础管道串联
def exercise1():
    """
    任务：
    1. 创建 prompt | llm | parser 的基础 chain
    2. 分别使用 invoke、stream、batch 方法
    3. 观察数据在每一步的变化
    """
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser

    prompt = ChatPromptTemplate.from_messages([
        ("system", "你是一个{role}"),
        ("human", "{question}")
    ])
    llm = ChatOpenAI(model="gpt-4o-mini")
    parser = StrOutputParser()

    chain = prompt | llm | parser

    # invoke
    result = chain.invoke({"role": "Python专家", "question": "什么是装饰器？"})
    print("invoke结果:", result[:100])

    # stream
    print("\nstream结果:")
    for chunk in chain.stream({"role": "Python专家", "question": "什么是GIL？"}):
        print(chunk, end="", flush=True)
    print()

    # batch
    inputs = [
        {"role": "Python专家", "question": "什么是生成器？"},
        {"role": "数据分析师", "question": "什么是数据清洗？"},
    ]
    results = chain.batch(inputs)
    print("\nbatch结果:")
    for i, r in enumerate(results):
        print(f"  {i+1}: {r[:80]}...")


# 练习2：RunnablePassthrough 与 assign
def exercise2():
    """
    任务：
    1. 使用 RunnablePassthrough 透传数据
    2. 使用 assign 在原数据上添加新字段
    3. 构建一个保留中间结果的 chain
    """
    from langchain_core.runnables import RunnablePassthrough, RunnableLambda

    # 基础透传
    passthrough = RunnablePassthrough()
    result = passthrough.invoke({"name": "张三", "age": 25})
    print("透传结果:", result)

    # assign 添加字段
    chain = RunnablePassthrough.assign(
        name_length=lambda x: len(x["name"]),
        greeting=lambda x: f"你好，{x['name']}！",
        is_adult=lambda x: x["age"] >= 18,
    )

    result = chain.invoke({"name": "张三", "age": 25})
    print("\nassign结果:", result)

    # 多步 assign
    pipeline = (
        RunnablePassthrough.assign(
            word_count=lambda x: len(x["text"].split()),
        )
        | RunnablePassthrough.assign(
            is_long=lambda x: x["word_count"] > 10,
            preview=lambda x: x["text"][:20] + "...",
        )
    )

    result = pipeline.invoke({"text": "LangChain is a framework for developing applications powered by language models"})
    print("\n多步assign结果:", result)


# 练习3：RunnableLambda 自定义函数
def exercise3():
    """
    任务：
    1. 将普通函数包装为 RunnableLambda
    2. 在 chain 中间插入自定义处理逻辑
    3. 实现数据格式转换
    """
    from langchain_core.runnables import RunnableLambda, RunnablePassthrough

    # 包装普通函数
    def to_upper(text: str) -> str:
        return text.upper()

    def add_prefix(text: str) -> str:
        return f"【处理结果】{text}"

    def count_info(text: str) -> dict:
        return {
            "text": text,
            "chars": len(text),
            "words": len(text.split()),
        }

    # 串联
    chain = (
        RunnableLambda(to_upper)
        | RunnableLambda(add_prefix)
        | RunnableLambda(count_info)
    )

    result = chain.invoke("hello world from langchain")
    print("函数链结果:", result)

    # lambda 也可以直接用
    chain2 = (
        (lambda x: x["text"].upper())
        | RunnableLambda(lambda x: {"result": x, "length": len(x)})
    )
    # 注意：第一个 lambda 不会自动转换，需要用 RunnableLambda
    chain2_fixed = (
        RunnableLambda(lambda x: x["text"].upper())
        | RunnableLambda(lambda x: {"result": x, "length": len(x)})
    )
    result2 = chain2_fixed.invoke({"text": "hello langchain"})
    print("lambda链结果:", result2)


# 练习4：RunnableParallel 并行执行
def exercise4():
    """
    任务：
    1. 使用 RunnableParallel 并行处理多个任务
    2. 将并行结果合并
    3. 实战：并行执行多个 LLM 调用
    """
    from langchain_core.runnables import RunnableParallel, RunnableLambda, RunnablePassthrough

    # 基础并行
    parallel = RunnableParallel(
        upper=RunnableLambda(lambda x: x["text"].upper()),
        lower=RunnableLambda(lambda x: x["text"].lower()),
        length=RunnableLambda(lambda x: len(x["text"])),
        words=RunnableLambda(lambda x: x["text"].split()),
    )

    result = parallel.invoke({"text": "Hello World"})
    print("并行结果:")
    for k, v in result.items():
        print(f"  {k}: {v}")

    # 字典简写方式（等价于 RunnableParallel）
    parallel2 = {
        "original": RunnablePassthrough(),
        "processed": RunnableLambda(lambda x: x["text"].upper()),
    }
    # 注意：字典方式需要在 chain 中使用才会被转换

    # 实战：并行 LLM 调用
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser

    llm = ChatOpenAI(model="gpt-4o-mini")
    parser = StrOutputParser()

    summary_chain = (
        ChatPromptTemplate.from_template("用一句话总结{topic}")
        | llm | parser
    )
    keywords_chain = (
        ChatPromptTemplate.from_template("列出{topic}的3个关键词，用逗号分隔")
        | llm | parser
    )

    parallel_llm = RunnableParallel(
        summary=summary_chain,
        keywords=keywords_chain,
    )

    result = parallel_llm.invoke({"topic": "人工智能"})
    print(f"\n总结: {result['summary']}")
    print(f"关键词: {result['keywords']}")


# 练习5：条件路由与复杂 Chain
def exercise5():
    """
    任务：
    1. 使用 RunnableBranch 实现条件路由
    2. 根据输入内容选择不同处理链
    3. 构建一个多功能助手 chain
    """
    from langchain_core.runnables import RunnableBranch, RunnableLambda
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser

    llm = ChatOpenAI(model="gpt-4o-mini")
    parser = StrOutputParser()

    # 不同功能的 chain
    code_chain = (
        ChatPromptTemplate.from_messages([
            ("system", "你是一个编程专家，只输出代码和简短解释。"),
            ("human", "{question}"),
        ]) | llm | parser
    )

    translate_chain = (
        ChatPromptTemplate.from_messages([
            ("system", "你是一个翻译专家，直接输出翻译结果。"),
            ("human", "{question}"),
        ]) | llm | parser
    )

    math_chain = (
        ChatPromptTemplate.from_messages([
            ("system", "你是一个数学专家，给出详细的计算过程。"),
            ("human", "{question}"),
        ]) | llm | parser
    )

    general_chain = (
        ChatPromptTemplate.from_messages([
            ("system", "你是一个通用助手。"),
            ("human", "{question}"),
        ]) | llm | parser
    )

    # 条件路由
    router = RunnableBranch(
        (lambda x: any(kw in x["question"] for kw in ["代码", "编程", "函数", "Python"]), code_chain),
        (lambda x: any(kw in x["question"] for kw in ["翻译", "translate", "英文"]), translate_chain),
        (lambda x: any(kw in x["question"] for kw in ["计算", "数学", "等于"]), math_chain),
        general_chain,  # 默认
    )

    # 测试
    questions = [
        "帮我写一个Python快速排序函数",
        "把'你好世界'翻译成英文",
        "计算 (15 + 27) * 3 等于多少",
        "今天天气怎么样",
    ]

    for q in questions:
        print(f"\n{'='*40}")
        print(f"问题: {q}")
        result = router.invoke({"question": q})
        print(f"回答: {result[:150]}...")


if __name__ == "__main__":
    print("请取消注释要运行的练习：")
    # exercise1()
    # exercise2()
    # exercise3()
    # exercise4()
    # exercise5()
