"""
5.7 LangChain框架入门 - 练习题
"""

# 练习1：环境配置与基础调用
# 安装依赖并完成第一次模型调用
def exercise1():
    """
    任务：
    1. 确保已安装 langchain, langchain-openai, langchain-core
    2. 配置 API Key（使用环境变量或 .env）
    3. 使用 ChatOpenAI 发送一条消息并打印回复
    """
    from langchain_openai import ChatOpenAI
    from langchain_core.messages import HumanMessage

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

    # 基础调用
    response = llm.invoke("用一句话介绍Python语言")
    print("基础调用结果:")
    print(response.content)
    print(f"Token使用: {response.response_metadata.get('token_usage', 'N/A')}")


# 练习2：消息类型
# 使用不同的消息类型构建对话
def exercise2():
    """
    任务：
    1. 创建包含 SystemMessage、HumanMessage、AIMessage 的消息列表
    2. 模拟一个多轮对话场景
    3. 观察系统消息对回复风格的影响
    """
    from langchain_openai import ChatOpenAI
    from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

    llm = ChatOpenAI(model="gpt-4o-mini")

    # 场景1：正式风格
    messages_formal = [
        SystemMessage(content="你是一位严谨的学术教授，回答要专业、正式。"),
        HumanMessage(content="什么是机器学习？"),
    ]

    # 场景2：轻松风格
    messages_casual = [
        SystemMessage(content="你是一个风趣幽默的朋友，回答要轻松有趣。"),
        HumanMessage(content="什么是机器学习？"),
    ]

    print("=== 正式风格 ===")
    print(llm.invoke(messages_formal).content)
    print("\n=== 轻松风格 ===")
    print(llm.invoke(messages_casual).content)

    # 多轮对话
    print("\n=== 多轮对话 ===")
    conversation = [
        SystemMessage(content="你是一个Python助手"),
        HumanMessage(content="什么是列表推导式？"),
        AIMessage(content="列表推导式是Python中创建列表的简洁语法，格式为 [expression for item in iterable]"),
        HumanMessage(content="能给个例子吗？"),
    ]
    print(llm.invoke(conversation).content)


# 练习3：模型参数实验
# 对比不同 temperature 和 max_tokens 的效果
def exercise3():
    """
    任务：
    1. 分别使用 temperature=0, 0.5, 1.0 调用同一个问题
    2. 设置 max_tokens 限制输出长度
    3. 对比结果差异
    """
    from langchain_openai import ChatOpenAI

    question = "写一个关于春天的句子"

    for temp in [0, 0.5, 1.0]:
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=temp, max_tokens=50)
        print(f"\n--- temperature={temp} ---")
        # 调用3次观察一致性
        for i in range(3):
            result = llm.invoke(question)
            print(f"  第{i+1}次: {result.content}")


# 练习4：批量调用与流式输出
# 使用 batch 和 stream 方法
def exercise4():
    """
    任务：
    1. 使用 batch 方法同时处理多个问题
    2. 使用 stream 方法实现流式输出
    3. 对比 invoke 和 batch 的效率
    """
    from langchain_openai import ChatOpenAI
    import time

    llm = ChatOpenAI(model="gpt-4o-mini")

    questions = [
        "Python的创始人是谁？",
        "JavaScript最初叫什么名字？",
        "Java和JavaScript有什么关系？",
    ]

    # 方式1：逐个调用
    start = time.time()
    for q in questions:
        llm.invoke(q)
    sequential_time = time.time() - start
    print(f"逐个调用耗时: {sequential_time:.2f}秒")

    # 方式2：批量调用
    start = time.time()
    results = llm.batch(questions)
    batch_time = time.time() - start
    print(f"批量调用耗时: {batch_time:.2f}秒")

    for q, r in zip(questions, results):
        print(f"\nQ: {q}")
        print(f"A: {r.content[:100]}...")

    # 方式3：流式输出
    print("\n--- 流式输出 ---")
    for chunk in llm.stream("用3句话介绍LangChain框架"):
        print(chunk.content, end="", flush=True)
    print()


# 练习5：多模型对比
# 对比不同模型的回答质量
def exercise5():
    """
    任务：
    1. 使用至少2个不同的模型回答同一问题
    2. 对比回答质量、速度、token消耗
    3. 总结各模型的特点
    """
    from langchain_openai import ChatOpenAI
    import time

    models = ["gpt-4o-mini", "gpt-4o"]
    question = "解释什么是递归，并给出一个Python示例"

    for model_name in models:
        print(f"\n{'='*40}")
        print(f"模型: {model_name}")
        print('='*40)

        llm = ChatOpenAI(model=model_name)

        start = time.time()
        response = llm.invoke(question)
        elapsed = time.time() - start

        print(f"回答: {response.content[:200]}...")
        print(f"耗时: {elapsed:.2f}秒")

        usage = response.response_metadata.get("token_usage", {})
        print(f"Token消耗: prompt={usage.get('prompt_tokens', '?')}, "
              f"completion={usage.get('completion_tokens', '?')}, "
              f"total={usage.get('total_tokens', '?')}")


if __name__ == "__main__":
    print("请取消注释要运行的练习：")
    # exercise1()
    # exercise2()
    # exercise3()
    # exercise4()
    # exercise5()
