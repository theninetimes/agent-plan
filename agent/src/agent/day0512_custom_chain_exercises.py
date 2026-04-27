"""
5.12 自定义Chain、组件调用 - 练习题
"""

# 练习1：自定义 Runnable 组件
def exercise1():
    """
    任务：
    1. 使用 RunnableLambda 包装自定义函数
    2. 使用 @chain 装饰器创建自定义 chain
    3. 继承 Runnable 类实现自定义组件
    """
    from langchain_core.runnables import RunnableLambda, Runnable, chain
    from typing import Any

    # 1. RunnableLambda
    def text_stats(text: str) -> dict:
        words = text.split()
        return {
            "text": text,
            "word_count": len(words),
            "char_count": len(text),
            "unique_words": len(set(words)),
        }

    stats_runnable = RunnableLambda(text_stats)
    result = stats_runnable.invoke("hello world hello langchain world")
    print("RunnableLambda结果:", result)

    # 2. @chain 装饰器
    @chain
    def smart_processor(input_dict: dict) -> str:
        text = input_dict["text"]
        mode = input_dict.get("mode", "stats")

        if mode == "stats":
            words = text.split()
            return f"词数: {len(words)}, 字符数: {len(text)}"
        elif mode == "reverse":
            return text[::-1]
        elif mode == "capitalize":
            return text.title()
        else:
            return text

    print("\n@chain - stats:", smart_processor.invoke({"text": "hello world", "mode": "stats"}))
    print("@chain - reverse:", smart_processor.invoke({"text": "hello world", "mode": "reverse"}))
    print("@chain - capitalize:", smart_processor.invoke({"text": "hello world", "mode": "capitalize"}))

    # 3. 自定义 Runnable 类
    class TextFormatter(Runnable):
        def __init__(self, template: str = "[{text}]"):
            self.template = template

        def invoke(self, input: Any, config=None) -> str:
            if isinstance(input, dict):
                return self.template.format(**input)
            return self.template.format(text=input)

    bracket_formatter = TextFormatter(template="【{text}】")
    arrow_formatter = TextFormatter(template=">>> {text} <<<")

    print("\n自定义Runnable:")
    print(bracket_formatter.invoke("重要通知"))
    print(arrow_formatter.invoke("重要通知"))

    # 在 chain 中使用
    pipeline = stats_runnable | RunnableLambda(lambda x: x["text"]) | bracket_formatter
    print("组合chain:", pipeline.invoke("hello world"))


# 练习2：定义和使用工具
def exercise2():
    """
    任务：
    1. 使用 @tool 装饰器定义多个工具
    2. 使用 StructuredTool 定义结构化工具
    3. 查看工具的名称、描述、参数结构
    """
    from langchain_core.tools import tool, StructuredTool
    from pydantic import BaseModel, Field
    import math

    # @tool 定义
    @tool
    def calculator(expression: str) -> str:
        """计算数学表达式。输入一个数学表达式字符串，如 '2+3*4'。"""
        try:
            # 安全的数学计算（仅允许基本运算）
            allowed = set("0123456789+-*/()._ ")
            if not all(c in allowed for c in expression):
                return "错误：包含不允许的字符"
            result = eval(expression, {"__builtins__": {}}, {"math": math})
            return str(result)
        except Exception as e:
            return f"计算错误: {e}"

    @tool
    def string_tool(text: str, operation: str) -> str:
        """对文本进行操作。operation可选: upper, lower, reverse, length"""
        ops = {
            "upper": lambda t: t.upper(),
            "lower": lambda t: t.lower(),
            "reverse": lambda t: t[::-1],
            "length": lambda t: str(len(t)),
        }
        if operation in ops:
            return ops[operation](text)
        return f"未知操作: {operation}"

    # 查看工具信息
    print("=== calculator 工具 ===")
    print(f"  名称: {calculator.name}")
    print(f"  描述: {calculator.description}")
    print(f"  参数: {calculator.args_schema.schema()}")

    print("\n=== string_tool 工具 ===")
    print(f"  名称: {string_tool.name}")
    print(f"  描述: {string_tool.description}")
    print(f"  参数: {string_tool.args_schema.schema()}")

    # 直接调用工具
    print(f"\n计算 2+3*4: {calculator.invoke({'expression': '2+3*4'})}")
    print(f"反转文本: {string_tool.invoke({'text': 'hello', 'operation': 'reverse'})}")

    # StructuredTool
    class ConvertInput(BaseModel):
        value: float = Field(description="要转换的数值")
        from_unit: str = Field(description="源单位(km/mi/m)")
        to_unit: str = Field(description="目标单位(km/mi/m)")

    def unit_convert(value: float, from_unit: str, to_unit: str) -> str:
        rates = {
            ("km", "mi"): 0.621371,
            ("mi", "km"): 1.60934,
            ("km", "m"): 1000,
            ("m", "km"): 0.001,
        }
        key = (from_unit, to_unit)
        if key in rates:
            result = value * rates[key]
            return f"{value}{from_unit} = {result:.2f}{to_unit}"
        return f"不支持 {from_unit} -> {to_unit} 的转换"

    convert_tool = StructuredTool.from_function(
        func=unit_convert,
        name="unit_converter",
        description="单位转换工具",
        args_schema=ConvertInput,
    )

    print(f"\n单位转换: {convert_tool.invoke({'value': 10, 'from_unit': 'km', 'to_unit': 'mi'})}")


# 练习3：模型绑定工具与工具调用
def exercise3():
    """
    任务：
    1. 将工具绑定到模型
    2. 让模型自动决定是否调用工具
    3. 执行工具调用并将结果返回模型
    """
    from langchain_openai import ChatOpenAI
    from langchain_core.tools import tool
    from langchain_core.messages import HumanMessage, ToolMessage

    @tool
    def get_weather(city: str) -> str:
        """获取城市天气信息。输入城市名称。"""
        weather_data = {
            "北京": "晴天, 25°C, 湿度30%",
            "上海": "多云, 22°C, 湿度65%",
            "广州": "阵雨, 28°C, 湿度80%",
            "深圳": "晴转多云, 27°C, 湿度60%",
        }
        return weather_data.get(city, f"未找到{city}的天气信息")

    @tool
    def calculate(expression: str) -> str:
        """计算数学表达式。"""
        try:
            return str(eval(expression))
        except Exception as e:
            return f"错误: {e}"

    # 绑定工具
    llm = ChatOpenAI(model="gpt-4o-mini")
    tools = [get_weather, calculate]
    llm_with_tools = llm.bind_tools(tools)
    tool_map = {t.name: t for t in tools}

    # 测试问题
    questions = [
        "北京今天天气怎么样？",
        "计算 (100 + 200) * 3",
        "你好，请自我介绍",  # 不需要工具
    ]

    for question in questions:
        print(f"\n{'='*40}")
        print(f"问题: {question}")

        response = llm_with_tools.invoke(question)

        if response.tool_calls:
            print(f"模型决定调用工具:")
            for tc in response.tool_calls:
                print(f"  工具: {tc['name']}, 参数: {tc['args']}")

                # 执行工具
                result = tool_map[tc['name']].invoke(tc['args'])
                print(f"  结果: {result}")

                # 将结果返回模型
                messages = [
                    HumanMessage(content=question),
                    response,
                    ToolMessage(content=result, tool_call_id=tc['id']),
                ]
                final = llm_with_tools.invoke(messages)
                print(f"最终回答: {final.content}")
        else:
            print(f"直接回答: {response.content}")


# 练习4：自定义 OutputParser
def exercise4():
    """
    任务：
    1. 继承 BaseOutputParser 实现自定义解析器
    2. 解析带编号的列表文本
    3. 解析 key: value 格式的文本
    """
    from langchain_core.output_parsers import BaseOutputParser
    from typing import List, Dict
    import re

    # 列表解析器
    class NumberedListParser(BaseOutputParser[List[str]]):
        """解析带编号的列表"""

        def parse(self, text: str) -> List[str]:
            lines = text.strip().split("\n")
            items = []
            for line in lines:
                cleaned = line.strip()
                # 去掉各种编号格式
                cleaned = re.sub(r'^[\d]+[.)\-]\s*', '', cleaned)
                cleaned = re.sub(r'^[-*•]\s*', '', cleaned)
                if cleaned:
                    items.append(cleaned)
            return items

        @property
        def _type(self) -> str:
            return "numbered_list"

    # Key-Value 解析器
    class KeyValueParser(BaseOutputParser[Dict[str, str]]):
        """解析 key: value 格式"""

        def parse(self, text: str) -> Dict[str, str]:
            result = {}
            for line in text.strip().split("\n"):
                if ":" in line or "：" in line:
                    # 支持中英文冒号
                    parts = re.split(r'[:：]', line, maxsplit=1)
                    if len(parts) == 2:
                        key = parts[0].strip()
                        value = parts[1].strip()
                        if key:
                            result[key] = value
            return result

        @property
        def _type(self) -> str:
            return "key_value"

    # 测试
    list_parser = NumberedListParser()
    test_list = """1. Python
2. JavaScript
3. Java
4. Go
5. Rust"""
    print("列表解析:", list_parser.parse(test_list))

    kv_parser = KeyValueParser()
    test_kv = """名称：Python
创始人：Guido van Rossum
年份：1991
类型：解释型语言"""
    print("KV解析:", kv_parser.parse(test_kv))


# 练习5：综合实战 - 带工具的智能助手
def exercise5():
    """
    任务：
    1. 定义多个工具（计算、天气、翻译）
    2. 实现完整的工具调用循环
    3. 支持多轮对话和多工具调用
    """
    from langchain_openai import ChatOpenAI
    from langchain_core.tools import tool
    from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

    @tool
    def calculate(expression: str) -> str:
        """计算数学表达式，如 '2+3*4'"""
        try:
            return str(eval(expression))
        except Exception as e:
            return f"计算错误: {e}"

    @tool
    def get_weather(city: str) -> str:
        """获取城市天气"""
        data = {
            "北京": "晴, 25°C", "上海": "多云, 22°C",
            "广州": "阵雨, 28°C", "深圳": "晴, 27°C",
        }
        return data.get(city, f"未找到{city}天气")

    @tool
    def translate_text(text: str, target: str) -> str:
        """翻译文本（模拟），target为目标语言"""
        return f"[{target}] {text}"

    # 设置
    llm = ChatOpenAI(model="gpt-4o-mini")
    tools = [calculate, get_weather, translate_text]
    llm_with_tools = llm.bind_tools(tools)
    tool_map = {t.name: t for t in tools}

    def chat(question: str, history: list = None):
        if history is None:
            history = []

        messages = [
            {"role": "system", "content": "你是一个智能助手，可以计算、查天气和翻译。"},
        ] + history + [
            {"role": "user", "content": question}
        ]

        response = llm_with_tools.invoke(messages)

        # 工具调用循环
        iterations = 0
        while response.tool_calls and iterations < 5:
            messages.append(response)
            for tc in response.tool_calls:
                print(f"  调用工具: {tc['name']}({tc['args']})")
                result = tool_map[tc['name']].invoke(tc['args'])
                print(f"  工具结果: {result}")
                messages.append(ToolMessage(content=result, tool_call_id=tc['id']))
            response = llm_with_tools.invoke(messages)
            iterations += 1

        return response.content

    # 测试多种问题
    questions = [
        "北京天气怎么样？",
        "帮我计算 (15 + 27) * 3",
        "把'你好世界'翻译成英文",
        "北京和上海哪个更热？",
    ]

    for q in questions:
        print(f"\n{'='*40}")
        print(f"用户: {q}")
        answer = chat(q)
        print(f"助手: {answer}")


if __name__ == "__main__":
    print("请取消注释要运行的练习：")
    # exercise1()
    # exercise2()
    # exercise3()
    # exercise4()
    # exercise5()
