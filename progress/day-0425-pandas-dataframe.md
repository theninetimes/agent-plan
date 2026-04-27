# 4.25 今日学习：Pandas DataFrame、分组聚合

## 学习目标
1. 掌握 DataFrame 的创建与基本属性
2. 熟练使用行列选取与筛选
3. 掌握数据增删改操作
4. 理解分组聚合（groupby）的原理与用法
5. 掌握排序、透视表等常用操作
6. 了解数据的读取与导出

---

## 一、DataFrame 简介

DataFrame 是 Pandas 的核心数据结构，可以理解为一个**带行标签和列标签的二维表格**，每一列是一个 Series。

```
        姓名  年龄  城市
  0     张三   25  北京
  1     李四   30  上海
  2     王五   28  广州
  ↑              ↑
  index          columns
```

---

## 二、DataFrame 创建

### 2.1 从字典创建（最常用）
```python
import pandas as pd

# 字典的 key 是列名，value 是该列的数据
data = {
    '姓名': ['张三', '李四', '王五', '赵六', '钱七'],
    '年龄': [25, 30, 28, 35, 22],
    '城市': ['北京', '上海', '广州', '北京', '深圳'],
    '薪资': [15000, 20000, 18000, 25000, 12000]
}
df = pd.DataFrame(data)
print(df)
#    姓名  年龄  城市    薪资
# 0  张三   25  北京  15000
# 1  李四   30  上海  20000
# 2  王五   28  广州  18000
# 3  赵六   35  北京  25000
# 4  钱七   22  深圳  12000
```

### 2.2 自定义索引
```python
df = pd.DataFrame(data, index=['a', 'b', 'c', 'd', 'e'])
```

### 2.3 从列表的列表创建
```python
data = [
    ['张三', 25, '北京'],
    ['李四', 30, '上海'],
    ['王五', 28, '广州']
]
df = pd.DataFrame(data, columns=['姓名', '年龄', '城市'])
```

### 2.4 从字典列表创建
```python
# 每个字典是一行
data = [
    {'姓名': '张三', '年龄': 25, '城市': '北京'},
    {'姓名': '李四', '年龄': 30, '城市': '上海'},
    {'姓名': '王五', '年龄': 28}  # 缺少的字段自动填 NaN
]
df = pd.DataFrame(data)
```

### 2.5 从 NumPy 数组创建
```python
import numpy as np

arr = np.random.randint(60, 100, size=(4, 3))
df = pd.DataFrame(arr, columns=['语文', '数学', '英语'],
                  index=['学生1', '学生2', '学生3', '学生4'])
```

---

## 三、DataFrame 基本属性

```python
df = pd.DataFrame({
    '姓名': ['张三', '李四', '王五', '赵六'],
    '年龄': [25, 30, 28, 35],
    '薪资': [15000, 20000, 18000, 25000]
})

df.shape       # (4, 3)    4行3列
df.columns     # Index(['姓名', '年龄', '薪资'])
df.index       # RangeIndex(start=0, stop=4, step=1)
df.dtypes      # 每列的数据类型
df.size        # 12  元素总数
df.values      # 转为 NumPy 二维数组

df.head(2)     # 前2行（默认5行）
df.tail(2)     # 后2行
df.info()      # 概览：列名、非空数、类型、内存
df.describe()  # 数值列的统计摘要
```

---

## 四、列操作

### 4.1 选取列
```python
# 单列 → 返回 Series
df['姓名']
df.姓名          # 也可以，但列名有空格或特殊字符时不行

# 多列 → 返回 DataFrame
df[['姓名', '薪资']]
```

### 4.2 添加列
```python
# 直接赋值
df['部门'] = ['技术', '市场', '技术', '管理']

# 基于已有列计算
df['年薪'] = df['薪资'] * 12

# 条件赋值
df['薪资等级'] = pd.cut(df['薪资'], bins=[0, 15000, 20000, 50000],
                       labels=['低', '中', '高'])

# insert 插入到指定位置
df.insert(1, '工号', ['E001', 'E002', 'E003', 'E004'])
```

### 4.3 删除列
```python
df.drop('年薪', axis=1)             # 返回新 DataFrame
df.drop(['部门', '薪资等级'], axis=1)  # 删多列

df.drop('年薪', axis=1, inplace=True)  # 原地修改（不推荐）

# 也可以用 del
del df['年薪']

# pop 删除并返回该列
col = df.pop('部门')
```

### 4.4 重命名列
```python
df.rename(columns={'姓名': 'name', '年龄': 'age'})

# 全部重命名
df.columns = ['name', 'age', 'salary']
```

---

## 五、行操作

### 5.1 选取行
```python
df = pd.DataFrame({
    '姓名': ['张三', '李四', '王五', '赵六'],
    '年龄': [25, 30, 28, 35],
    '城市': ['北京', '上海', '广州', '北京'],
    '薪资': [15000, 20000, 18000, 25000]
})

# loc：标签索引
df.loc[0]              # 第0行，返回 Series
df.loc[0:2]            # 第0~2行（包含2！）
df.loc[[0, 3]]         # 第0和第3行

# iloc：位置索引
df.iloc[0]             # 第0行
df.iloc[0:2]           # 第0~1行（不包含2）
df.iloc[[0, 3]]        # 第0和第3行
```

### 5.2 行列联合选取
```python
# loc[行, 列]
df.loc[0, '姓名']             # '张三'
df.loc[0:2, ['姓名', '薪资']]  # 前3行的姓名和薪资
df.loc[:, '姓名']              # 所有行的姓名列

# iloc[行, 列]
df.iloc[0, 1]                # 25（第0行第1列）
df.iloc[0:2, 0:3]            # 前2行前3列
df.iloc[:, [0, 3]]           # 所有行的第0和第3列
```

### 5.3 条件筛选
```python
# 单条件
df[df['年龄'] > 28]
df[df['城市'] == '北京']

# 多条件（& 和 |，每个条件加括号）
df[(df['年龄'] > 25) & (df['薪资'] > 16000)]
df[(df['城市'] == '北京') | (df['城市'] == '上海')]

# isin
df[df['城市'].isin(['北京', '上海'])]

# query 方法（更简洁）
df.query('年龄 > 25 and 薪资 > 16000')
df.query('城市 == "北京"')

# 字符串条件
df[df['姓名'].str.contains('张')]
```

### 5.4 添加行
```python
# append 已废弃，用 concat
new_row = pd.DataFrame({'姓名': ['孙八'], '年龄': [27], '城市': ['杭州'], '薪资': [16000]})
df = pd.concat([df, new_row], ignore_index=True)

# loc 直接添加
df.loc[len(df)] = ['周九', 32, '成都', 22000]
```

### 5.5 删除行
```python
df.drop(0)              # 删除索引为0的行
df.drop([0, 2])         # 删除多行

# 条件删除
df = df[df['薪资'] >= 15000]   # 保留薪资>=15000的行

# 重置索引
df = df.reset_index(drop=True)
```

---

## 六、数据修改

```python
# 修改单个值
df.loc[0, '薪资'] = 16000
df.iloc[0, 3] = 16000

# 批量修改
df.loc[df['城市'] == '北京', '薪资'] = df.loc[df['城市'] == '北京', '薪资'] * 1.1

# replace
df['城市'] = df['城市'].replace({'北京': 'Beijing', '上海': 'Shanghai'})

# apply 对列操作
df['薪资'] = df['薪资'].apply(lambda x: round(x, -2))  # 四舍五入到百位

# applymap 对每个元素操作（DataFrame级别）
df[['年龄', '薪资']].map(lambda x: f"{x:,}")  # 加千分位
```

---

## 七、排序

```python
# 按值排序
df.sort_values('薪资')                          # 薪资升序
df.sort_values('薪资', ascending=False)          # 薪资降序
df.sort_values(['城市', '薪资'], ascending=[True, False])  # 先按城市升序，再按薪资降序

# 按索引排序
df.sort_index()
df.sort_index(ascending=False)

# 排名
df['薪资排名'] = df['薪资'].rank(ascending=False, method='min')
```

---

## 八、分组聚合（groupby）

### 8.1 基本用法
groupby 的核心思想：**拆分 → 应用 → 合并（Split-Apply-Combine）**

```python
df = pd.DataFrame({
    '部门': ['技术', '市场', '技术', '管理', '市场', '技术'],
    '姓名': ['张三', '李四', '王五', '赵六', '钱七', '孙八'],
    '薪资': [15000, 12000, 18000, 25000, 13000, 20000],
    '年龄': [25, 30, 28, 35, 26, 32]
})

# 按部门分组，计算薪资均值
df.groupby('部门')['薪资'].mean()
# 管理    25000.0
# 市场    12500.0
# 技术    17666.7

# 按部门分组，多个聚合
df.groupby('部门')['薪资'].agg(['mean', 'max', 'min', 'count'])
```

### 8.2 多列分组
```python
df = pd.DataFrame({
    '城市': ['北京', '北京', '上海', '上海', '北京', '上海'],
    '部门': ['技术', '市场', '技术', '市场', '技术', '技术'],
    '薪资': [15000, 12000, 18000, 13000, 20000, 16000]
})

df.groupby(['城市', '部门'])['薪资'].mean()
# 城市  部门
# 上海  市场    13000.0
#       技术    17000.0
# 北京  市场    12000.0
#       技术    17500.0
```

### 8.3 agg 自定义聚合
```python
# 不同列使用不同聚合函数
df.groupby('部门').agg({
    '薪资': ['mean', 'max'],
    '年龄': ['min', 'max']
})

# 命名聚合（更清晰）
df.groupby('部门').agg(
    平均薪资=('薪资', 'mean'),
    最高薪资=('薪资', 'max'),
    人数=('姓名', 'count'),
    平均年龄=('年龄', 'mean')
)
```

### 8.4 transform（保留原始形状）
```python
# 添加一列"部门平均薪资"
df['部门平均薪资'] = df.groupby('部门')['薪资'].transform('mean')

# 计算每人薪资与部门均值的差
df['薪资差'] = df['薪资'] - df.groupby('部门')['薪资'].transform('mean')
```

### 8.5 filter（按组筛选）
```python
# 只保留平均薪资 > 15000 的部门
df.groupby('部门').filter(lambda g: g['薪资'].mean() > 15000)
```

### 8.6 遍历分组
```python
for name, group in df.groupby('部门'):
    print(f"--- {name} ---")
    print(group)
    print()
```

---

## 九、透视表与交叉表

### 9.1 pivot_table
```python
df = pd.DataFrame({
    '日期': ['周一', '周一', '周二', '周二'],
    '城市': ['北京', '上海', '北京', '上海'],
    '销量': [100, 150, 120, 130]
})

# 透视表：行=日期，列=城市，值=销量
df.pivot_table(values='销量', index='日期', columns='城市', aggfunc='sum')
#      北京  上海
# 周一  100  150
# 周二  120  130

# 添加汇总行列
df.pivot_table(values='销量', index='日期', columns='城市',
               aggfunc='sum', margins=True, margins_name='合计')
```

### 9.2 crosstab 交叉表
```python
# 统计频次
pd.crosstab(df['城市'], df['部门'])

# 带归一化
pd.crosstab(df['城市'], df['部门'], normalize='index')  # 按行归一化
```

---

## 十、数据读取与导出

### 10.1 CSV
```python
# 读取
df = pd.read_csv('data.csv')
df = pd.read_csv('data.csv', encoding='utf-8', index_col=0)
df = pd.read_csv('data.csv', usecols=['姓名', '薪资'])  # 只读部分列

# 导出
df.to_csv('output.csv', index=False, encoding='utf-8-sig')  # utf-8-sig 解决Excel乱码
```

### 10.2 Excel
```python
# 需要 pip install openpyxl
df = pd.read_excel('data.xlsx', sheet_name='Sheet1')
df.to_excel('output.xlsx', index=False)
```

### 10.3 JSON
```python
df = pd.read_json('data.json')
df.to_json('output.json', orient='records', force_ascii=False)
```

---

## 速查表

| 操作 | 代码 |
|------|------|
| 创建 | `pd.DataFrame(dict)`, `pd.DataFrame(list, columns=)` |
| 选列 | `df['col']`, `df[['col1', 'col2']]` |
| 选行 | `df.loc[label]`, `df.iloc[pos]` |
| 联合选取 | `df.loc[行, 列]`, `df.iloc[行, 列]` |
| 条件筛选 | `df[df['col'] > val]`, `df.query('col > val')` |
| 添加列 | `df['new'] = values` |
| 删除 | `df.drop('col', axis=1)`, `df.drop(index)` |
| 排序 | `df.sort_values('col')`, `df.sort_index()` |
| 分组聚合 | `df.groupby('col').agg()` |
| 透视表 | `df.pivot_table(values, index, columns, aggfunc)` |
| 读取 | `pd.read_csv()`, `pd.read_excel()` |
| 导出 | `df.to_csv()`, `df.to_excel()` |
