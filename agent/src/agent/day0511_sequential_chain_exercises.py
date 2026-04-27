"""
5.11 LLMChain、SequentialChain实战 - 练习题
"""

# 练习1：简单顺序链
def exercise1():
    """
    任务：
    1. 创建 步骤1→生成故事 步骤2→翻译成英文 的顺序链
    2. 使用 lambda 在步骤间传递数据
    3. 打印每一步的中间结果
    """
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    from langchain_core.runnables import RunnableLambda

    llm = ChatOpenAI(model="gpt-4o-mini")
    parser = StrOutputParser()

    # 步骤1：生成故事
    step1 = ChatPromptTemplate.from_template(
        "写一个关于{topic}的50字小故事"
    ) | llm | parser

    # 步骤2：翻译
    step2 = ChatPromptTemplate.from_template(
        "将以下中文翻译成英文：\n{story}"
    ) | llm | parser

    # 步骤3：提取关键词
    step3 = ChatPromptTemplate.from_template(
        "从以下英文文本中提取3个关键词（逗号分隔）：\n{english}"
    ) | llm | parser

    # 串联（带中间结果打印）
    def log_and_pass(key):
        def _fn(value):
            print(f"  [{key}]: {value[:80]}...")
            return {key: value}
        return RunnableLambda(_fn)

    chain = (
        step1
        | log_and_pass("story")
        | step2
        | log_and_pass("english")
        | step3
    )

    print("=== 顺序链执行 ===")
    result = chain.invoke({"topic": "太空探险"})
    print(f"\n最终结果: {result}")


# 练习2：使用 assign 保留中间结果
def exercise2():
    """
    任务：
    1. 使用 RunnablePassthrough.assign 构建多步链
    2. 保留每一步的中间结果
    3. 最终获得包含所有步骤输出的字典
    """
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    from langchain_core.runnables import RunnablePassthrough

    llm = ChatOpenAI(model="gpt-4o-mini")
    parser = StrOutputParser()

    # 各步骤的 chain
    summarize = ChatPromptTemplate.from_template(
        "总结以下文本（一句话）：\n{text}"
    ) | llm | parser

    sentiment = ChatPromptTemplate.from_template(
        "分析以下文本的情感（正面/负面/中性），只输出一个词：\n{text}"
    ) | llm | parser

    title = ChatPromptTemplate.from_template(
        "为以下摘要起一个标题（10字以内）：\n{summary}"
    ) | llm | parser

    # 串联，保留所有中间结果
    chain = (
        RunnablePassthrough.assign(summary=summarize)
        | RunnablePassthrough.assign(sentiment=sentiment)
        | RunnablePassthrough.assign(title=title)
    )

    result = chain.invoke({
        "text": "今天在公园散步，看到了美丽的樱花盛开，孩子们在草地上奔跑嬉戏，老人们在亭子里下棋。春天真是一个令人愉悦的季节。"
    })

    print("=== 完整结果 ===")
    for key, value in result.items():
        print(f"  {key}: {value}")


# 练习3：并行步骤的顺序链
def exercise3():
    """
    任务：
    1. 步骤1：生成文章
    2. 步骤2（并行）：同时生成摘要和关键词
    3. 步骤3：根据摘要和关键词生成标题
    """
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    from langchain_core.runnables import RunnablePassthrough

    llm = ChatOpenAI(model="gpt-4o-mini")
    parser = StrOutputParser()

    article_chain = ChatPromptTemplate.from_template(
        "写一篇关于{topic}的短文（100字）"
    ) | llm | parser

    summary_chain = ChatPromptTemplate.from_template(
        "用一句话总结：\n{article}"
    ) | llm | parser

    keywords_chain = ChatPromptTemplate.from_template(
        "提取3个关键词（逗号分隔）：\n{article}"
    ) | llm | parser

    title_chain = ChatPromptTemplate.from_template(
        "根据摘要和关键词生成标题（10字以内）：\n摘要：{summary}\n关键词：{keywords}"
    ) | llm | parser

    # 串联
    pipeline = (
        RunnablePassthrough.assign(article=article_chain)       # 步骤1
        | RunnablePassthrough.assign(                            # 步骤2（并行）
            summary=summary_chain,
            keywords=keywords_chain,
        )
        | RunnablePassthrough.assign(title=title_chain)          # 步骤3
    )

    result = pipeline.invoke({"topic": "人工智能的未来"})

    print("=== 文章生成流水线 ===")
    for key in ["topic", "article", "summary", "keywords", "title"]:
        print(f"\n--- {key} ---")
        print(result[key])


# 练习4：多语言并行翻译
def exercise4():
    """
    任务：
    1. 使用 RunnableParallel 并行翻译成多种语言
    2. 统计翻译结果的字符数
    3. 汇总输出
    """
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    from langchain_core.runnables import RunnableParallel, RunnablePassthrough

    llm = ChatOpenAI(model="gpt-4o-mini")
    parser = StrOutputParser()

    def make_translate_chain(language):
        return (
            ChatPromptTemplate.from_template(f"翻译成{language}，只输出翻译结果：\n{{text}}")
            | llm | parser
        )

    # 并行翻译
    multi_translate = RunnableParallel(
        english=make_translate_chain("英文"),
        japanese=make_translate_chain("日文"),
        korean=make_translate_chain("韩文"),
        french=make_translate_chain("法文"),
    )

    result = multi_translate.invoke({"text": "人工智能正在改变世界"})

    print("=== 多语言翻译结果 ===")
    for lang, translation in result.items():
        print(f"  {lang:10s}: {translation} (字符数: {len(translation)})")


# 练习5：代码生成与审查流水线
def exercise5():
    """
    任务：
    1. 步骤1：根据需求生成代码
    2. 步骤2：审查代码找出问题
    3. 步骤3：根据审查意见改进代码
    4. 对比原始代码和改进后的代码
    """
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    from langchain_core.runnables import RunnablePassthrough

    llm = ChatOpenAI(model="gpt-4o-mini")
    parser = StrOutputParser()

    generate = (
        ChatPromptTemplate.from_messages([
            ("system", "你是Python程序员。只输出代码，用```python```包裹。"),
            ("human", "实现：{requirement}"),
        ]) | llm | parser
    )

    review = (
        ChatPromptTemplate.from_messages([
            ("system", "你是代码审查专家。列出代码问题和改进建议。"),
            ("human", "审查以下代码：\n{code}"),
        ]) | llm | parser
    )

    improve = (
        ChatPromptTemplate.from_messages([
            ("system", "你是高级Python工程师。根据审查意见改进代码，只输出改进后的代码。"),
            ("human", "原始代码：\n{code}\n\n审查意见：\n{review}\n\n请改进："),
        ]) | llm | parser
    )

    # 流水线
    pipeline = (
        RunnablePassthrough.assign(code=generate)
        | RunnablePassthrough.assign(review=review)
        | RunnablePassthrough.assign(improved=improve)
    )

    result = pipeline.invoke({"requirement": "实现一个LRU缓存类"})

    print("=== 代码生成与审查 ===")
    print("\n--- 需求 ---")
    print(result["requirement"])
    print("\n--- 原始代码 ---")
    print(result["code"])
    print("\n--- 审查意见 ---")
    print(result["review"])
    print("\n--- 改进后代码 ---")
    print(result["improved"])


if __name__ == "__main__":
    print("请取消注释要运行的练习：")
    # exercise1()
    # exercise2()
    # exercise3()
    # exercise4()
    # exercise5()
