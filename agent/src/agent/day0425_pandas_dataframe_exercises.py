"""4.25 Pandas DataFrame 练习题"""
import pandas as pd
import numpy as np


def exercise1():
    """练习1：DataFrame 基础操作"""
    print("--- 练习1：DataFrame 基础操作 ---\n")

    # 创建员工数据
    df = pd.DataFrame({
        '姓名': ['张三', '李四', '王五', '赵六', '钱七', '孙八'],
        '年龄': [25, 30, 28, 35, 22, 32],
        '部门': ['技术', '市场', '技术', '管理', '市场', '技术'],
        '城市': ['北京', '上海', '广州', '北京', '深圳', '上海'],
        '薪资': [15000, 12000, 18000, 25000, 10000, 20000]
    })
    print("员工表：")
    print(df)
    print(f"\n形状：{df.shape}")
    print(f"列名：{list(df.columns)}")

    # 1. 选取姓名和薪资两列
    print("\n姓名和薪资：")
    print(df[['姓名', '薪资']])

    # 2. 选取前3行
    print("\n前3行：")
    print(df.head(3))

    # 3. 选取第2行第3列的值
    print(f"\n第2行第3列（iloc）：{df.iloc[1, 2]}")

    # 4. 添加"年薪"列
    df['年薪'] = df['薪资'] * 12
    print("\n添加年薪后：")
    print(df)

    # 5. 查看数值列统计摘要
    print("\n统计摘要：")
    print(df.describe())


def exercise2():
    """练习2：条件筛选与修改"""
    print("--- 练习2：条件筛选与修改 ---\n")

    df = pd.DataFrame({
        '姓名': ['张三', '李四', '王五', '赵六', '钱七', '孙八', '周九', '吴十'],
        '年龄': [25, 30, 28, 35, 22, 32, 27, 40],
        '部门': ['技术', '市场', '技术', '管理', '市场', '技术', '管理', '市场'],
        '城市': ['北京', '上海', '广州', '北京', '深圳', '上海', '北京', '广州'],
        '薪资': [15000, 12000, 18000, 25000, 10000, 20000, 22000, 14000]
    })

    # 1. 筛选薪资大于15000的员工
    print("薪资 > 15000：")
    print(df[df['薪资'] > 15000])

    # 2. 筛选在北京且年龄大于25的员工
    print("\n北京且年龄 > 25：")
    print(df[(df['城市'] == '北京') & (df['年龄'] > 25)])

    # 3. 用 query 筛选技术部门或管理部门的员工
    print("\n技术或管理部门（query）：")
    print(df.query('部门 == "技术" or 部门 == "管理"'))

    # 4. 给所有技术部门员工涨薪15%
    df.loc[df['部门'] == '技术', '薪资'] = (df.loc[df['部门'] == '技术', '薪资'] * 1.15).astype(int)
    print("\n技术部门涨薪15%后：")
    print(df[df['部门'] == '技术'][['姓名', '薪资']])

    # 5. 添加薪资等级列
    df['等级'] = pd.cut(df['薪资'], bins=[0, 12000, 18000, 50000], labels=['初级', '中级', '高级'])
    print("\n添加等级后：")
    print(df[['姓名', '薪资', '等级']])


def exercise3():
    """练习3：排序与排名"""
    print("--- 练习3：排序与排名 ---\n")

    np.random.seed(42)
    df = pd.DataFrame({
        '姓名': ['学生' + str(i) for i in range(1, 11)],
        '语文': np.random.randint(60, 100, 10),
        '数学': np.random.randint(60, 100, 10),
        '英语': np.random.randint(60, 100, 10)
    })
    df['总分'] = df[['语文', '数学', '英语']].sum(axis=1)
    print("成绩表：")
    print(df)

    # 1. 按总分降序排列
    df_sorted = df.sort_values('总分', ascending=False)
    print("\n按总分降序：")
    print(df_sorted)

    # 2. 添加排名列
    df['排名'] = df['总分'].rank(ascending=False, method='min').astype(int)
    print("\n添加排名：")
    print(df.sort_values('排名')[['姓名', '总分', '排名']])

    # 3. 先按数学降序，数学相同再按语文降序
    df_multi = df.sort_values(['数学', '语文'], ascending=[False, False])
    print("\n按数学→语文排序：")
    print(df_multi[['姓名', '数学', '语文']])

    # 4. 找出每科的最高分和对应的学生
    for subject in ['语文', '数学', '英语']:
        idx = df[subject].idxmax()
        print(f"{subject}最高分：{df.loc[idx, '姓名']} ({df.loc[idx, subject]})")


def exercise4():
    """练习4：分组聚合"""
    print("--- 练习4：分组聚合 ---\n")

    df = pd.DataFrame({
        '部门': ['技术', '技术', '技术', '市场', '市场', '管理', '管理', '技术'],
        '级别': ['初级', '中级', '高级', '初级', '中级', '高级', '中级', '中级'],
        '姓名': ['张三', '李四', '王五', '赵六', '钱七', '孙八', '周九', '吴十'],
        '薪资': [12000, 18000, 28000, 10000, 15000, 30000, 20000, 17000],
        '年龄': [24, 28, 35, 23, 30, 40, 33, 27]
    })
    print("员工数据：")
    print(df)

    # 1. 按部门统计平均薪资和人数
    print("\n各部门统计：")
    dept_stats = df.groupby('部门').agg(
        平均薪资=('薪资', 'mean'),
        最高薪资=('薪资', 'max'),
        人数=('姓名', 'count')
    )
    print(dept_stats)

    # 2. 按部门和级别分组统计
    print("\n部门+级别统计：")
    multi_stats = df.groupby(['部门', '级别'])['薪资'].mean()
    print(multi_stats)

    # 3. 用 transform 添加"部门平均薪资"和"薪资差异"列
    df['部门均薪'] = df.groupby('部门')['薪资'].transform('mean').astype(int)
    df['薪资差异'] = df['薪资'] - df['部门均薪']
    print("\n添加部门对比后：")
    print(df[['姓名', '部门', '薪资', '部门均薪', '薪资差异']])

    # 4. 筛选平均薪资 > 16000 的部门
    print("\n平均薪资 > 16000 的部门：")
    high_dept = df.groupby('部门').filter(lambda g: g['薪资'].mean() > 16000)
    print(high_dept[['姓名', '部门', '薪资']])


def exercise5():
    """练习5：综合实战 - 销售数据分析"""
    print("--- 练习5：综合实战 - 销售数据分析 ---\n")

    np.random.seed(42)
    n = 20
    df = pd.DataFrame({
        '日期': pd.date_range('2026-01-01', periods=n, freq='D'),
        '商品': np.random.choice(['手机', '电脑', '耳机', '平板'], n),
        '城市': np.random.choice(['北京', '上海', '广州', '深圳'], n),
        '数量': np.random.randint(1, 10, n),
        '单价': np.random.choice([99, 299, 1999, 4999, 6999], n)
    })
    df['金额'] = df['数量'] * df['单价']
    print("销售数据（前10行）：")
    print(df.head(10))

    # 1. 每种商品的总销售额和平均销售额
    print("\n各商品销售统计：")
    product_stats = df.groupby('商品').agg(
        总销售额=('金额', 'sum'),
        平均销售额=('金额', 'mean'),
        订单数=('金额', 'count')
    ).sort_values('总销售额', ascending=False)
    print(product_stats)

    # 2. 每个城市卖出最多的商品
    print("\n各城市销量最高的商品：")
    city_product = df.groupby(['城市', '商品'])['数量'].sum().reset_index()
    best = city_product.loc[city_product.groupby('城市')['数量'].idxmax()]
    print(best.to_string(index=False))

    # 3. 透视表：城市 x 商品 的总金额
    print("\n透视表（城市 x 商品 总金额）：")
    pivot = df.pivot_table(values='金额', index='城市', columns='商品',
                           aggfunc='sum', fill_value=0, margins=True, margins_name='合计')
    print(pivot)

    # 4. 找出单笔金额最大的前5笔订单
    print("\n单笔金额 TOP5：")
    top5 = df.nlargest(5, '金额')[['日期', '商品', '城市', '数量', '单价', '金额']]
    print(top5.to_string(index=False))

    # 5. 计算每笔订单金额占该商品总金额的百分比
    df['占比'] = df.groupby('商品')['金额'].transform(lambda x: x / x.sum() * 100)
    print("\n各订单占商品总金额百分比（前5行）：")
    print(df[['商品', '金额', '占比']].head().to_string(index=False))


if __name__ == "__main__":
    print("=" * 60)
    exercise1()

    print("\n" + "=" * 60)
    exercise2()

    print("\n" + "=" * 60)
    exercise3()

    print("\n" + "=" * 60)
    exercise4()

    print("\n" + "=" * 60)
    exercise5()
