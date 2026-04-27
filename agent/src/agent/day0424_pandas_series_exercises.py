"""4.24 Pandas Series 练习题"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


def exercise1():
    """练习1：Series 基础操作"""
    print("--- 练习1：Series 基础操作 ---\n")

    # 1. 用字典创建一个 Series，记录5种水果的价格
    fruits = pd.Series({
        '苹果': 5.5, '香蕉': 3.0, '橙子': 4.2, '葡萄': 8.8, '西瓜': 2.5
    }, name='水果价格')
    print("水果价格：")
    print(fruits)

    # 2. 取出价格最高和最低的水果
    print(f"\n最贵：{fruits.idxmax()} ({fruits.max()}元)")
    print(f"最便宜：{fruits.idxmin()} ({fruits.min()}元)")

    # 3. 筛选价格大于4元的水果
    print("\n价格 > 4元的水果：")
    print(fruits[fruits > 4])

    # 4. 所有水果涨价10%，打印新价格
    new_prices = fruits * 1.1
    print("\n涨价10%后：")
    print(new_prices.round(2))

    # 5. 计算所有水果的均价和总价
    print(f"\n均价：{fruits.mean():.2f}元")
    print(f"总价：{fruits.sum():.2f}元")


def exercise2():
    """练习2：索引对齐与运算"""
    print("--- 练习2：索引对齐与运算 ---\n")

    # 模拟两次考试成绩（部分科目不同）
    exam1 = pd.Series({'语文': 85, '数学': 92, '英语': 78, '物理': 88})
    exam2 = pd.Series({'数学': 88, '英语': 85, '物理': 90, '化学': 76})

    print("第一次考试：")
    print(exam1)
    print("\n第二次考试：")
    print(exam2)

    # 1. 直接相加，观察 NaN
    print("\n直接相加（注意NaN）：")
    print(exam1 + exam2)

    # 2. 用 fill_value=0 相加
    print("\nfill_value=0 相加：")
    print(exam1.add(exam2, fill_value=0))

    # 3. 计算两次都考了的科目的平均分
    common = exam1.index.intersection(exam2.index)
    avg = (exam1[common] + exam2[common]) / 2
    print(f"\n共同科目平均分：")
    print(avg)

    # 4. 找出第二次比第一次进步的科目
    diff = exam2[common] - exam1[common]
    improved = diff[diff > 0]
    print(f"\n进步的科目：")
    print(improved)


def exercise3():
    """练习3：缺失值处理"""
    print("--- 练习3：缺失值处理 ---\n")

    # 模拟一组有缺失的温度数据（一周每天的温度）
    temps = pd.Series(
        [22.5, np.nan, 24.0, np.nan, np.nan, 26.5, 25.0],
        index=['周一', '周二', '周三', '周四', '周五', '周六', '周日'],
        name='温度'
    )
    print("原始温度数据：")
    print(temps)

    # 1. 统计缺失值个数和比例
    print(f"\n缺失值个数：{temps.isna().sum()}")
    print(f"缺失比例：{temps.isna().mean():.1%}")

    # 2. 用均值填充
    filled_mean = temps.fillna(temps.mean())
    print("\n均值填充：")
    print(filled_mean.round(1))

    # 3. 用前向填充
    filled_ffill = temps.fillna(method='ffill')
    print("\n前向填充：")
    print(filled_ffill)

    # 4. 用线性插值
    filled_interp = temps.interpolate()
    print("\n线性插值：")
    print(filled_interp)

    # 5. 删除缺失值后计算均值
    print(f"\n删除缺失后的均值：{temps.dropna().mean():.2f}")


def exercise4():
    """练习4：数据清洗实战"""
    print("--- 练习4：数据清洗实战 ---\n")

    # 模拟一份杂乱的用户数据
    raw_data = pd.Series([
        '  张三  ', '李四', '张三', '  王五', '李四 ',
        '', '赵六', None, '张三', '  '
    ])
    print("原始数据：")
    print(raw_data)
    print(f"总条数：{len(raw_data)}")

    # 1. 去除首尾空格
    cleaned = raw_data.str.strip()
    print("\n去除空格后：")
    print(cleaned)

    # 2. 将空字符串替换为 NaN
    cleaned = cleaned.replace('', np.nan)
    print("\n空字符串替换为NaN后：")
    print(cleaned)

    # 3. 删除缺失值
    cleaned = cleaned.dropna()
    print(f"\n删除缺失后（剩余{len(cleaned)}条）：")
    print(cleaned)

    # 4. 去重
    unique = cleaned.drop_duplicates()
    print(f"\n去重后（剩余{len(unique)}条）：")
    print(unique)

    # 5. 统计每个人出现的次数
    print("\n出现次数：")
    print(cleaned.value_counts())


def exercise5():
    """练习5：字符串处理与apply"""
    print("--- 练习5：字符串处理与apply ---\n")

    # 模拟商品数据
    products = pd.Series([
        '苹果-5.5元/斤',
        '香蕉-3.0元/斤',
        '进口橙子-12.8元/斤',
        '葡萄-8.8元/斤',
        '西瓜-2.5元/斤'
    ])
    print("原始商品数据：")
    print(products)

    # 1. 提取商品名
    names = products.str.split('-').str[0]
    print("\n商品名：")
    print(names)

    # 2. 提取价格（数字部分）
    prices = products.str.extract(r'(\d+\.?\d*)')[0].astype(float)
    print("\n价格：")
    print(prices)

    # 3. 用 apply 给价格分类
    def price_level(price):
        if price >= 10:
            return '高价'
        elif price >= 5:
            return '中价'
        else:
            return '低价'

    levels = prices.apply(price_level)
    print("\n价格分类：")
    for name, price, level in zip(names, prices, levels):
        print(f"  {name}: {price}元 -> {level}")

    # 4. 判断是否包含"进口"
    is_imported = names.str.contains('进口')
    print(f"\n进口商品：")
    print(names[is_imported].values)


if __name__ == "__main__":
    print("=" * 50)
    exercise1()

    print("\n" + "=" * 50)
    exercise2()

    print("\n" + "=" * 50)
    exercise3()

    print("\n" + "=" * 50)
    exercise4()

    print("\n" + "=" * 50)
    exercise5()