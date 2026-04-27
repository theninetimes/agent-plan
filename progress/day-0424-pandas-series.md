# 4.24 今日学习：Pandas Series、数据清洗入门

## 学习目标
1. 理解 Pandas 是什么，与 NumPy 的关系
2. 掌握 Series 的创建与基本操作
3. 掌握 Series 的索引与筛选
4. 了解缺失值处理
5. 掌握基本的数据清洗方法
6. 了解字符串处理方法

---

## 一、Pandas 简介

### 1.1 什么是 Pandas
Pandas 是基于 NumPy 的数据分析库，提供两种核心数据结构：
- **Series**：一维带标签数组（本节重点）
- **DataFrame**：二维表格（明天学习）

### 1.2 Pandas vs NumPy

| 对比   | NumPy        | Pandas                  |
| ---- | ------------ | ----------------------- |
| 数据结构 | ndarray（纯数组） | Series / DataFrame（带标签） |
| 数据类型 | 同一类型         | 可以混合类型                  |
| 缺失值  | 不直接支持        | 内置 NaN 处理               |
| 适用场景 | 数值计算         | 数据分析、清洗                 |

### 1.3 安装
```bash
pip install pandas
```

---

## 二、Series 创建

### 2.1 从列表创建
```python
import pandas as pd

# 基本创建
s = pd.Series([10, 20, 30, 40, 50])
print(s)
# 0    10
# 1    20
# 2    30
# 3    40
# 4    50
# dtype: int64

# 左边 0~4 是索引（index），右边是值（values）
print(s.index)    # RangeIndex(start=0, stop=5, step=1)
print(s.values)   # [10 20 30 40 50]  这是一个 NumPy 数组
```

### 2.2 自定义索引
```python
# 用字符串作索引
s = pd.Series([90, 85, 78, 92], index=['语文', '数学', '英语', '物理'])
print(s)
# 语文    90
# 数学    85
# 英语    78
# 物理    92

# 索引可以是任意可哈希类型
s = pd.Series([100, 200, 300], index=[2024, 2025, 2026])
```

### 2.3 从字典创建
```python
# 字典的 key 自动成为索引
d = {'苹果': 5.5, '香蕉': 3.0, '橙子': 4.2, '葡萄': 8.8}
s = pd.Series(d)
print(s)
# 苹果    5.5
# 香蕉    3.0
# 橙子    4.2
# 葡萄    8.8
```

### 2.4 从标量创建
```python
# 标量会广播到所有索引
s = pd.Series(0, index=['a', 'b', 'c'])
# a    0
# b    0
# c    0
```

### 2.5 Series 属性
```python
s = pd.Series([10, 20, 30], index=['a', 'b', 'c'], name='my_data')

s.index      # Index(['a', 'b', 'c'], dtype='object')
s.values     # array([10, 20, 30])
s.dtype      # int64
s.size       # 3
s.shape      # (3,)
s.name       # 'my_data'
s.is_unique  # True 值是否唯一
```

---

## 三、Series 索引与切片

### 3.1 标签索引（loc）
```python
s = pd.Series([90, 85, 78, 92], index=['语文', '数学', '英语', '物理'])

# 单个标签
s['语文']           # 90
s.loc['语文']       # 90（推荐用 loc 明确语义）

# 多个标签
s[['语文', '英语']]     # 返回包含两个元素的 Series
s.loc[['语文', '英语']]

# 标签切片（注意：包含终点！与Python切片不同）
s.loc['语文':'英语']
# 语文    90
# 数学    85
# 英语    78    ← 包含终点
```

### 3.2 位置索引（iloc）
```python
# 按位置（和 NumPy 一样，左闭右开）
s.iloc[0]        # 90    第一个
s.iloc[-1]       # 92    最后一个
s.iloc[1:3]      # 数学85, 英语78（不包含位置3）
s.iloc[[0, 2]]   # 语文90, 英语78
```

### 3.3 loc vs iloc 区别（重要！）

| 特性 | loc（标签） | iloc（位置） |
|------|------------|-------------|
| 使用 | 标签名 | 整数位置 |
| 切片 | 包含终点 | 不包含终点 |
| 示例 | `s.loc['a':'c']` | `s.iloc[0:3]` |

```python
# 容易混淆的情况：当索引是整数时
s = pd.Series([10, 20, 30], index=[1, 3, 5])

s.loc[1]     # 10   标签为1的元素
s.iloc[1]    # 20   位置为1的元素（第二个）
s.loc[3]     # 20   标签为3的元素
s.iloc[3]    # 报错！只有3个元素，没有位置3

# 建议：始终用 loc 或 iloc，避免用 s[1] 产生歧义
```

### 3.4 布尔索引
```python
s = pd.Series([90, 55, 78, 42, 88], index=['小明', '小红', '小李', '小张', '小王'])

# 条件筛选
s[s >= 60]          # 及格的
s[s < 60]           # 不及格的
s[(s >= 70) & (s < 90)]  # 70~89之间

# 配合方法
s[s.between(70, 90)]     # 等价于 (s>=70) & (s<=90)
s[s.isin([90, 78])]      # 值在列表中的
```

---

## 四、Series 运算

### 4.1 向量化运算
```python
s = pd.Series([10, 20, 30, 40])

s + 5        # 每个元素 +5
s * 2        # 每个元素 ×2
s ** 2       # 每个元素平方
np.sqrt(s)   # 每个元素开方（可以用NumPy函数）
```

### 4.2 两个 Series 运算（自动对齐索引）
```python
s1 = pd.Series({'语文': 90, '数学': 85, '英语': 78})
s2 = pd.Series({'数学': 80, '英语': 92, '物理': 88})

s1 + s2
# 数学    165.0
# 物理      NaN    ← s1 没有物理，结果为 NaN
# 英语    170.0
# 语文      NaN    ← s2 没有语文，结果为 NaN

# 用 fill_value 指定缺失时的默认值
s1.add(s2, fill_value=0)
# 数学    165.0
# 物理     88.0
# 英语    170.0
# 语文     90.0
```

### 4.3 统计方法
```python
s = pd.Series([90, 55, 78, 42, 88, 95, 67])

s.sum()        # 515     求和
s.mean()       # 73.57   均值
s.median()     # 78.0    中位数
s.std()        # 19.55   标准差
s.min()        # 42      最小值
s.max()        # 95      最大值
s.count()      # 7       非NaN个数

s.describe()   # 一次输出所有统计信息
# count     7.0
# mean     73.57
# std      19.55
# min      42.0
# 25%      61.0
# 50%      78.0
# 75%      89.0
# max      95.0

s.value_counts()     # 各值出现次数（常用于分类数据）
s.idxmax()           # 最大值的索引标签
s.idxmin()           # 最小值的索引标签
s.nlargest(3)        # 最大的3个
s.nsmallest(3)       # 最小的3个
```

---

## 五、缺失值处理

### 5.1 什么是缺失值
```python
import numpy as np

s = pd.Series([1, 2, np.nan, 4, None, 6])
print(s)
# 0    1.0
# 1    2.0
# 2    NaN     ← 缺失值
# 3    4.0
# 4    NaN     ← None 也会变成 NaN
# 5    6.0

# NaN 是 float 类型，所以整数列有 NaN 时会变成 float
```

### 5.2 检测缺失值
```python
s.isna()       # 也可以用 s.isnull()
# 0    False
# 1    False
# 2     True    ← 是缺失值
# 3    False
# 4     True
# 5    False

s.notna()      # 取反，非缺失为True

s.isna().sum()   # 缺失值个数：2
s.isna().mean()  # 缺失比例：0.333
```

### 5.3 删除缺失值
```python
s.dropna()      # 删除所有 NaN，返回新 Series
# 0    1.0
# 1    2.0
# 3    4.0
# 5    6.0
```

### 5.4 填充缺失值
```python
# 用固定值填充
s.fillna(0)          # 用0填充

# 用统计值填充
s.fillna(s.mean())   # 用均值填充
s.fillna(s.median()) # 用中位数填充

# 前向填充（用前一个有效值）
s.fillna(method='ffill')
# 0    1.0
# 1    2.0
# 2    2.0    ← 用前面的2填充
# 3    4.0
# 4    4.0    ← 用前面的4填充
# 5    6.0

# 后向填充（用后一个有效值）
s.fillna(method='bfill')
```

### 5.5 插值
```python
s = pd.Series([1, np.nan, np.nan, 4, np.nan, 6])

s.interpolate()  # 线性插值
# 0    1.0
# 1    2.0    ← 1和4之间线性插值
# 2    3.0
# 3    4.0
# 4    5.0    ← 4和6之间线性插值
# 5    6.0
```

---

## 六、数据清洗常用操作

### 6.1 重复值处理
```python
s = pd.Series(['苹果', '香蕉', '苹果', '橙子', '香蕉', '苹果'])

s.duplicated()      # 标记重复项（首次出现为False）
# 0    False
# 1    False
# 2     True
# 3    False
# 4     True
# 5     True

s.duplicated().sum()   # 重复了3个

s.drop_duplicates()    # 去重，保留首次出现
# 0    苹果
# 1    香蕉
# 3    橙子

s.drop_duplicates(keep='last')   # 保留最后一次出现
s.drop_duplicates(keep=False)    # 完全去除（出现过多次的全删）
```

### 6.2 替换值
```python
s = pd.Series([1, 2, 999, 4, -1, 6])

# 单值替换
s.replace(999, np.nan)

# 多值替换
s.replace({999: np.nan, -1: 0})

# 条件替换用 where / mask
s.where(s > 0, 0)     # 条件为True保留，False替换为0
s.mask(s > 100, np.nan)  # 条件为True替换为NaN，False保留
```

### 6.3 排序
```python
s = pd.Series([30, 10, 40, 20], index=['c', 'a', 'd', 'b'])

# 按值排序
s.sort_values()               # 升序
s.sort_values(ascending=False) # 降序

# 按索引排序
s.sort_index()
# a    10
# b    20
# c    30
# d    40

# 排名
s.rank()
# c    3.0
# a    1.0
# d    4.0
# b    2.0
```

### 6.4 类型转换
```python
s = pd.Series(['1', '2', '3', '4'])

s.astype(int)          # 转为整数
s.astype(float)        # 转为浮点数

# 安全转换（无法转换的变为 NaN）
pd.to_numeric(pd.Series(['1', '2', 'abc', '4']), errors='coerce')
# 0    1.0
# 1    2.0
# 2    NaN    ← 'abc' 无法转换
# 3    4.0
```

### 6.5 apply 自定义函数
```python
s = pd.Series([85, 42, 78, 95, 55])

# 用 apply 对每个元素执行自定义操作
def grade(score):
    if score >= 90:
        return '优秀'
    elif score >= 60:
        return '及格'
    else:
        return '不及格'

s.apply(grade)
# 0      及格
# 1    不及格
# 2      及格
# 3      优秀
# 4    不及格

# 用 lambda 简化
s.apply(lambda x: '及格' if x >= 60 else '不及格')

# map 也可以做映射
mapping = {85: 'B', 42: 'F', 78: 'C', 95: 'A', 55: 'F'}
s.map(mapping)
```

---

## 七、字符串处理（str 访问器）

```python
s = pd.Series(['  Hello World  ', 'PYTHON', 'data science', 'Machine Learning'])

# 通过 .str 访问字符串方法
s.str.lower()          # 全部小写
s.str.upper()          # 全部大写
s.str.title()          # 首字母大写
s.str.strip()          # 去除首尾空格
s.str.len()            # 每个字符串的长度
s.str.contains('data') # 是否包含'data'，返回布尔Series
s.str.startswith('M')  # 是否以'M'开头
s.str.replace(' ', '_')  # 替换空格为下划线
s.str.split(' ')       # 按空格分割，返回列表的Series

# 实用示例：清洗手机号
phones = pd.Series(['138-1234-5678', '139 8765 4321', '13612345678'])
phones.str.replace(r'[-\s]', '', regex=True)
# 0    13812345678
# 1    13987654321
# 2    13612345678

# 提取数字
s = pd.Series(['价格: 99元', '价格: 199元', '价格: 59元'])
s.str.extract(r'(\d+)').astype(int)
# 提取出 99, 199, 59
```

---

## 速查表

| 操作 | 代码 |
|------|------|
| 创建 | `pd.Series(data, index=)` |
| 标签索引 | `s.loc['a']`, `s.loc['a':'c']` |
| 位置索引 | `s.iloc[0]`, `s.iloc[0:3]` |
| 布尔索引 | `s[s > 0]`, `s[s.between(1,5)]` |
| 统计 | `s.mean()`, `s.describe()`, `s.value_counts()` |
| 缺失值 | `s.isna()`, `s.dropna()`, `s.fillna()` |
| 去重 | `s.duplicated()`, `s.drop_duplicates()` |
| 替换 | `s.replace()`, `s.where()`, `s.mask()` |
| 排序 | `s.sort_values()`, `s.sort_index()` |
| 类型转换 | `s.astype()`, `pd.to_numeric()` |
| 自定义 | `s.apply(func)`, `s.map(dict)` |
| 字符串 | `s.str.lower()`, `s.str.contains()`, `s.str.replace()` |
