"""
5.9 ChatPromptTemplate对话模板 - 练习题
"""

# 练习1：基础 ChatPromptTemplate
def exercise1():
    """
    任务：
    1. 使用 from_messages 创建包含 system 和 human 的模板
    2. 使用消息类创建等价模板
    3. 对比两种创建方式的结果
    """
    from langchain_core.prompts import (
        ChatPromptTemplate,
        SystemMessagePromptTemplate,
        HumanMessagePromptTemplate,
    )

    # 方式1：元组格式
    prompt1 = ChatPromptTemplate.from_messages([
        ("system", "你是一个{role}，用{style}风格回答。"),
        ("human", "{question}"),
    ])

    # 方式2：消息类格式
    prompt2 = ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template("你是一个{role}，用{style}风格回答。"),
        HumanMessagePromptTemplate.from_template("{question}"),
    ])

    # 填充变量
    params = {"role": "历史老师", "style": "幽默", "question": "秦始皇是谁？"}

    messages1 = prompt1.invoke(params)
    messages2 = prompt2.invoke(params)

    print("方式1结果:")
    for msg in messages1.to_messages():
        print(f"  {msg.type}: {msg.content}")

    print("\n方式2结果:")
    for msg in messages2.to_messages():
        print(f"  {msg.type}: {msg.content}")


# 练习2：MessagesPlaceholder 对话历史
def exercise2():
    """
    任务：
    1. 创建支持对话历史的模板
    2. 模拟多轮对话，将历史消息传入
    3. 测试 optional=True 的效果
    """
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    from langchain_core.messages import HumanMessage, AIMessage

    # 带历史的模板
    prompt = ChatPromptTemplate.from_messages([
        ("system", "你是一个helpful assistant。记住用户的信息。"),
        MessagesPlaceholder(variable_name="history"),
        ("human", "{input}"),
    ])

    # 模拟对话历史
    history = [
        HumanMessage(content="我叫小明"),
        AIMessage(content="你好小明！很高兴认识你。"),
        HumanMessage(content="我最喜欢Python"),
        AIMessage(content="Python是个很好的选择！"),
    ]

    messages = prompt.invoke({
        "history": history,
        "input": "你还记得我叫什么吗？我喜欢什么语言？"
    })

    print("完整消息列表:")
    for msg in messages.to_messages():
        print(f"  [{msg.type}] {msg.content}")

    # 可选的 MessagesPlaceholder
    prompt_optional = ChatPromptTemplate.from_messages([
        ("system", "你是助手"),
        MessagesPlaceholder(variable_name="history", optional=True),
        ("human", "{input}"),
    ])

    # 不传历史也能用
    messages_no_history = prompt_optional.invoke({"input": "你好"})
    print("\n无历史消息:")
    for msg in messages_no_history.to_messages():
        print(f"  [{msg.type}] {msg.content}")


# 练习3：Few-shot 对话模板
def exercise3():
    """
    任务：
    1. 用 MessagesPlaceholder 插入 few-shot 示例
    2. 创建一个中英文翻译的 few-shot 对话
    3. 测试模型是否能学会翻译模式
    """
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    from langchain_core.messages import HumanMessage, AIMessage

    # few-shot 示例
    examples = [
        HumanMessage(content="苹果"),
        AIMessage(content="apple"),
        HumanMessage(content="电脑"),
        AIMessage(content="computer"),
        HumanMessage(content="人工智能"),
        AIMessage(content="artificial intelligence"),
    ]

    prompt = ChatPromptTemplate.from_messages([
        ("system", "你是一个中英文词汇翻译器。用户输入中文词，你只输出英文翻译，不做解释。"),
        MessagesPlaceholder(variable_name="examples"),
        ("human", "{word}"),
    ])

    # 构建消息
    test_words = ["机器学习", "深度学习", "自然语言处理"]
    for word in test_words:
        messages = prompt.invoke({
            "examples": examples,
            "word": word,
        })
        print(f"\n--- 翻译 '{word}' ---")
        print(f"消息数量: {len(messages.to_messages())}")
        # 这里只打印模板结果，实际使用需要接 llm
        print(f"最后一条: [{messages.to_messages()[-1].type}] {messages.to_messages()[-1].content}")


# 练习4：模板组合与嵌套
def exercise4():
    """
    任务：
    1. 创建两个独立模板（system 和 human）
    2. 使用 + 运算符拼接
    3. 实现嵌套模板（内层格式化后传入外层）
    """
    from langchain_core.prompts import ChatPromptTemplate, PromptTemplate

    # 模板拼接
    system_part = ChatPromptTemplate.from_messages([
        ("system", "你是{role}。你的专长是{expertise}。"),
    ])

    user_part = ChatPromptTemplate.from_messages([
        ("human", "{question}"),
    ])

    # 拼接
    full_prompt = system_part + user_part
    print("拼接后的变量:", full_prompt.input_variables)

    messages = full_prompt.invoke({
        "role": "AI工程师",
        "expertise": "LangChain框架",
        "question": "LCEL有什么优势？"
    })
    for msg in messages.to_messages():
        print(f"  [{msg.type}] {msg.content}")

    # 嵌套模板
    inner_template = PromptTemplate.from_template(
        "分析目标：{target}\n分析维度：{dimensions}\n输出要求：{requirements}"
    )

    outer_prompt = ChatPromptTemplate.from_messages([
        ("system", "你是专业的数据分析师"),
        ("human", "{analysis_request}"),
    ])

    # 先格式化内层
    inner_result = inner_template.format(
        target="2024年销售数据",
        dimensions="月度趋势、地区分布、产品类别",
        requirements="用表格形式呈现"
    )

    # 传入外层
    messages = outer_prompt.invoke({"analysis_request": inner_result})
    print("\n嵌套模板结果:")
    for msg in messages.to_messages():
        print(f"  [{msg.type}] {msg.content[:100]}...")


# 练习5：综合实战 - 角色扮演对话系统
def exercise5():
    """
    任务：
    1. 创建一个支持角色扮演的对话模板
    2. 支持动态角色设定、对话历史、few-shot
    3. 串联模型并进行多轮对话
    """
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    from langchain_core.messages import HumanMessage, AIMessage
    from langchain_core.output_parsers import StrOutputParser

    llm = ChatOpenAI(model="gpt-4o-mini")

    # 角色扮演模板
    prompt = ChatPromptTemplate.from_messages([
        ("system", """你是{character}。
性格特点：{personality}
说话风格：{style}
知识背景：{background}
请始终保持角色设定，不要跳出角色。"""),
        MessagesPlaceholder(variable_name="examples", optional=True),
        MessagesPlaceholder(variable_name="history", optional=True),
        ("human", "{input}"),
    ])

    chain = prompt | llm | StrOutputParser()

    # 角色设定
    role_config = {
        "character": "诸葛亮",
        "personality": "智慧、沉稳、深谋远虑",
        "style": "文言文与白话文混用，善用比喻和典故",
        "background": "三国时期蜀汉丞相，精通兵法、天文、政治",
    }

    # 示例对话
    examples = [
        HumanMessage(content="先生，天下大势如何？"),
        AIMessage(content="天下大势，分久必合，合久必分。今虽乱世纷争，然明主在侧，吾辈当尽心辅佐，以安天下百姓。"),
    ]

    # 模拟多轮对话
    history = []
    questions = [
        "先生认为如何才能成为一个好的领导者？",
        "那关于用人之道呢？",
        "先生对当今科技发展怎么看？",
    ]

    for q in questions:
        result = chain.invoke({
            **role_config,
            "examples": examples,
            "history": history,
            "input": q,
        })
        print(f"\n用户: {q}")
        print(f"诸葛亮: {result}")

        # 更新历史
        history.append(HumanMessage(content=q))
        history.append(AIMessage(content=result))


if __name__ == "__main__":
    print("请取消注释要运行的练习：")
    # exercise1()
    # exercise2()
    # exercise3()
    # exercise4()
    # exercise5()
