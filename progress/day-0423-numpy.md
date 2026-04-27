# 4.23 今日学习：NumPy基础、数组创建与运算

## 学习目标
1. 理解 NumPy 是什么，为什么要用它
2. 掌握数组的多种创建方式
3. 掌握数组的基本运算与广播机制
4. 熟练使用索引与切片
5. 掌握数组变形与拼接
6. 了解常用数学与统计函数

---

## 一、NumPy 简介

### 1.1 什么是 NumPy
NumPy（Numerical Python）是 Python 科学计算的基础库，几乎所有数据分析和机器学习库（Pandas、Scikit-learn、TensorFlow）都依赖它。

### 1.2 为什么不用 Python 列表
```python
import time

# Python 列表求和
py_list = list(range(1000000))
start = time.time()
sum(py_list)
print(f"Python列表耗时: {time.time() - start:.4f}s")

# NumPy 数组求和
import numpy as np
np_arr = np.arange(1000000)
start = time.time()
np.sum(np_arr)
print(f"NumPy数组耗时: {time.time() - start:.4f}s")
# NumPy 通常快 10~100 倍
```

**原因：**
- NumPy 底层用 C 语言实现，连续内存存储
- Python 列表存的是对象引用，内存不连续，每次运算都要类型检查
- NumPy 支持向量化运算，避免 Python 层面的 for 循环

### 1.3 安装
```bash
pip install numpy
```

---

## 二、数组创建

### 2.1 从已有数据创建
```python
import numpy as np

# 一维数组
a = np.array([1, 2, 3, 4, 5])
print(a)          # [1 2 3 4 5]
print(type(a))    # <class 'numpy.ndarray'>

# 二维数组（矩阵）
b = np.array([[1, 2, 3],
              [4, 5, 6]])
print(b)
# [[1 2 3]
#  [4 5 6]]

# 三维数组
c = np.array([[[1, 2], [3, 4]],
              [[5, 6], [7, 8]]])
print(c.shape)    # (2, 2, 2)

# 指定数据类型
d = np.array([1, 2, 3], dtype=np.float64)
print(d)          # [1. 2. 3.]
print(d.dtype)    # float64
```

### 2.2 快捷创建函数
```python
# 全0数组
np.zeros((3, 4))          # 3行4列全0，默认float64
np.zeros((3, 4), dtype=int)  # 整型全0

# 全1数组
np.ones((2, 3))           # 2行3列全1

# 填充指定值
np.full((2, 3), 7)        # 2行3列全7
# [[7 7 7]
#  [7 7 7]]

# 单位矩阵
np.eye(3)
# [[1. 0. 0.]
#  [0. 1. 0.]
#  [0. 0. 1.]]

# 空数组（未初始化，值随机，速度快）
np.empty((2, 3))
```

### 2.3 序列创建
```python
# arange：类似 Python 的 range，支持浮点步长
np.arange(0, 10, 2)       # [0, 2, 4, 6, 8]
np.arange(0, 1, 0.2)      # [0. , 0.2, 0.4, 0.6, 0.8]

# linspace：等间隔，指定个数（包含终点）
np.linspace(0, 1, 5)      # [0.  , 0.25, 0.5 , 0.75, 1.  ]

# logspace：对数等间隔
np.logspace(0, 2, 5)      # [1, 3.16, 10, 31.6, 100]  即10^0到10^2
```

### 2.4 随机数创建
```python
# 0~1均匀分布
np.random.rand(3, 3)

# 标准正态分布（均值0，标准差1）
np.random.randn(3, 3)

# 指定范围的随机整数
np.random.randint(1, 100, size=(3, 4))   # 1~99的3x4整数矩阵

# 设置随机种子（保证结果可复现）
np.random.seed(42)
np.random.rand(3)    # 每次运行结果一样

# 从数组中随机选择
np.random.choice([10, 20, 30, 40, 50], size=3, replace=False)
# 不放回抽取3个
```

---

## 三、数组属性

```python
a = np.array([[1, 2, 3],
              [4, 5, 6]])

a.shape      # (2, 3)    形状：2行3列
a.ndim       # 2         维度数
a.size       # 6         元素总数
a.dtype      # int64     数据类型
a.itemsize   # 8         每个元素占用字节数
a.nbytes     # 48        数组总字节数 = size * itemsize
```

### 数据类型转换
```python
a = np.array([1, 2, 3])
b = a.astype(np.float32)   # 转为float32
print(b.dtype)              # float32

# 常见dtype：int32, int64, float32, float64, bool, str
```

---

## 四、数组运算

### 4.1 逐元素运算（向量化）
```python
a = np.array([1, 2, 3])
b = np.array([4, 5, 6])

# 算术运算 —— 对应位置逐个计算
a + b       # [5, 7, 9]
a - b       # [-3, -3, -3]
a * b       # [4, 10, 18]   注意：不是矩阵乘法！
a / b       # [0.25, 0.4, 0.5]
a ** 2      # [1, 4, 9]
a % 2       # [1, 0, 1]     取余
a // 2      # [0, 1, 1]     整除

# 比较运算 —— 返回布尔数组
a > 2       # [False, False, True]
a == 2      # [False, True, False]
a != 2      # [True, False, True]
```

### 4.2 广播机制（Broadcasting）
当两个形状不同的数组运算时，NumPy 会自动"广播"较小的数组。

```python
# 标量与数组
a = np.array([[1, 2, 3],
              [4, 5, 6]])
a + 10
# [[11, 12, 13],
#  [14, 15, 16]]

# 一维与二维
row = np.array([10, 20, 30])   # shape (3,)
a + row
# [[11, 22, 33],
#  [14, 25, 36]]    每一行都加上 row

# 列向量与二维
col = np.array([[100],
                [200]])         # shape (2, 1)
a + col
# [[101, 102, 103],
#  [204, 205, 206]]   每一列都加上 col
```

**广播规则：**
1. 从右往左对齐维度
2. 维度为1的可以广播（扩展）
3. 维度不为1且不相等 → 报错

```python
# shape (3, 4) + shape (4,)    → OK，(4,)广播成(3, 4)
# shape (3, 4) + shape (3, 1)  → OK，(3,1)广播成(3, 4)
# shape (3, 4) + shape (3,)    → 报错！右对齐后4≠3
```

### 4.3 矩阵乘法
```python
a = np.array([[1, 2],
              [3, 4]])
b = np.array([[5, 6],
              [7, 8]])

# 矩阵乘法（三种写法）
np.dot(a, b)    # 方法1
a @ b           # 方法2（推荐，Python 3.5+）
a.dot(b)        # 方法3

# 结果：
# [[19, 22],
#  [43, 50]]

# 注意区分：
a * b    # 逐元素相乘，不是矩阵乘法！
# [[ 5, 12],
#  [21, 32]]
```

---

## 五、索引与切片

### 5.1 一维数组
```python
a = np.array([10, 20, 30, 40, 50])

a[0]        # 10        第一个元素
a[-1]       # 50        最后一个元素
a[1:4]      # [20, 30, 40]  切片（左闭右开）
a[:3]       # [10, 20, 30]  前3个
a[::2]      # [10, 30, 50]  步长为2
a[::-1]     # [50, 40, 30, 20, 10]  反转
```

### 5.2 二维数组
```python
b = np.array([[1, 2, 3],
              [4, 5, 6],
              [7, 8, 9]])

# 单个元素
b[0, 1]     # 2     第0行第1列
b[2, -1]    # 9     第2行最后一列

# 取行
b[0]        # [1, 2, 3]     第0行
b[0:2]      # [[1,2,3],[4,5,6]]  前2行

# 取列
b[:, 0]     # [1, 4, 7]     第0列
b[:, 1:]    # [[2,3],[5,6],[8,9]]  第1列开始

# 子矩阵
b[0:2, 1:3]  # [[2,3],[5,6]]  前2行的第1~2列
```

### 5.3 花式索引（Fancy Indexing）
```python
a = np.array([10, 20, 30, 40, 50])

# 用数组作为索引，取多个指定位置
a[[0, 2, 4]]    # [10, 30, 50]
a[[3, 1, 0]]    # [40, 20, 10]  可以任意顺序

# 二维花式索引
b = np.array([[1, 2, 3],
              [4, 5, 6],
              [7, 8, 9]])
b[[0, 2]]          # [[1,2,3],[7,8,9]]  取第0行和第2行
b[[0, 1, 2], [0, 1, 2]]  # [1, 5, 9]  取对角线元素
```

### 5.4 布尔索引
```python
a = np.array([15, 23, 8, 42, 37, 5])

# 条件筛选
a[a > 20]           # [23, 42, 37]
a[a % 2 == 0]       # [8, 42]
a[(a > 10) & (a < 40)]  # [15, 23, 37]  注意用 & 不是 and
a[(a < 10) | (a > 35)]  # [8, 42, 37, 5]  用 | 不是 or

# np.where：条件替换
np.where(a > 20, a, 0)   # [0, 23, 0, 42, 37, 0]  大于20保留，否则置0
np.where(a > 20, '大', '小')  # ['小','大','小','大','大','小']
```

### 5.5 视图 vs 副本（重要！）
```python
a = np.array([1, 2, 3, 4, 5])

# 切片是视图（共享内存）
b = a[1:4]
b[0] = 99
print(a)    # [1, 99, 3, 4, 5]  a也被修改了！

# 花式索引是副本
c = a[[1, 2, 3]]
c[0] = 0
print(a)    # [1, 99, 3, 4, 5]  a不受影响

# 显式复制
d = a[1:4].copy()
d[0] = 0
print(a)    # a不受影响
```

---

## 六、数组变形与拼接

### 6.1 变形
```python
a = np.arange(12)    # [0, 1, 2, ..., 11]

# reshape：改变形状（元素总数不变）
b = a.reshape(3, 4)
# [[ 0,  1,  2,  3],
#  [ 4,  5,  6,  7],
#  [ 8,  9, 10, 11]]

# -1 表示自动计算
a.reshape(2, -1)     # (2, 6)  自动算出列数
a.reshape(-1, 3)     # (4, 3)  自动算出行数

# flatten / ravel：展平为一维
b.flatten()          # 返回副本
b.ravel()            # 返回视图

# 转置
b.T
# [[ 0,  4,  8],
#  [ 1,  5,  9],
#  [ 2,  6, 10],
#  [ 3,  7, 11]]

# 增加维度
a = np.array([1, 2, 3])     # shape (3,)
a[np.newaxis, :]             # shape (1, 3)  变成行向量
a[:, np.newaxis]             # shape (3, 1)  变成列向量
```

### 6.2 拼接与拆分
```python
a = np.array([[1, 2], [3, 4]])
b = np.array([[5, 6], [7, 8]])

# 垂直拼接（上下）
np.vstack([a, b])
# [[1, 2],
#  [3, 4],
#  [5, 6],
#  [7, 8]]

# 水平拼接（左右）
np.hstack([a, b])
# [[1, 2, 5, 6],
#  [3, 4, 7, 8]]

# concatenate：通用拼接，指定轴
np.concatenate([a, b], axis=0)  # 同vstack
np.concatenate([a, b], axis=1)  # 同hstack

# 拆分
c = np.arange(12).reshape(4, 3)
np.vsplit(c, 2)    # 垂直切成2份
np.hsplit(c, 3)    # 水平切成3份
```

---

## 七、常用数学与统计函数

### 7.1 聚合函数
```python
a = np.array([[1, 2, 3],
              [4, 5, 6]])

np.sum(a)          # 21      全部求和
np.sum(a, axis=0)  # [5, 7, 9]   按列求和（沿行方向压缩）
np.sum(a, axis=1)  # [6, 15]     按行求和（沿列方向压缩）

np.mean(a)         # 3.5     均值
np.median(a)       # 3.5     中位数
np.std(a)          # 1.707   标准差
np.var(a)          # 2.916   方差

np.min(a)          # 1       最小值
np.max(a)          # 6       最大值
np.argmin(a)       # 0       最小值的展平索引
np.argmax(a)       # 5       最大值的展平索引

np.cumsum(a)       # [1, 3, 6, 10, 15, 21]  累加
np.cumprod(a)      # [1, 2, 6, 24, 120, 720] 累乘
```

**axis 理解技巧：**
- `axis=0`：沿行方向操作（结果的行消失了），即"压扁行"→ 得到每列的结果
- `axis=1`：沿列方向操作（结果的列消失了），即"压扁列"→ 得到每行的结果

### 7.2 数学函数
```python
a = np.array([1, 4, 9, 16])

np.sqrt(a)         # [1, 2, 3, 4]       平方根
np.abs(a)          # 绝对值
np.exp(a)          # e的幂
np.log(a)          # 自然对数
np.log2(a)         # 以2为底对数
np.log10(a)        # 以10为底对数

np.sin(a)          # 正弦
np.cos(a)          # 余弦
np.round(a, 2)     # 四舍五入到2位小数
np.ceil(a)         # 向上取整
np.floor(a)        # 向下取整
```

### 7.3 排序
```python
a = np.array([3, 1, 4, 1, 5, 9])

np.sort(a)            # [1, 1, 3, 4, 5, 9]  返回排序后的副本
np.argsort(a)         # [1, 3, 0, 2, 4, 5]  返回排序后的索引

# 二维排序
b = np.array([[3, 1, 2],
              [6, 4, 5]])
np.sort(b, axis=1)    # 每行排序
np.sort(b, axis=0)    # 每列排序
```

### 7.4 集合操作
```python
a = np.array([1, 2, 3, 4, 5])
b = np.array([3, 4, 5, 6, 7])

np.unique(a)              # 去重
np.intersect1d(a, b)      # [3, 4, 5]  交集
np.union1d(a, b)          # [1,2,3,4,5,6,7]  并集
np.setdiff1d(a, b)        # [1, 2]    差集（a有b没有）
np.in1d(a, b)             # [F, F, T, T, T]  a中元素是否在b中
```

---

## 八、实战练习

### 练习1：基础操作
```python
# 1. 创建一个 5x5 的随机整数矩阵（范围1~100）
m = np.random.randint(1, 101, size=(5, 5))
print("矩阵：\n", m)

# 2. 计算每行的和
print("每行的和：", np.sum(m, axis=1))

# 3. 计算每列的均值
print("每列的均值：", np.mean(m, axis=0))

# 4. 找出大于50的元素
print("大于50的元素：", m[m > 50])

# 5. 将矩阵转置并与原矩阵做矩阵乘法
result = m.T @ m
print("转置乘积：\n", result)
```

### 练习2：数据处理模拟
```python
# 模拟5个学生3门课的成绩
np.random.seed(42)
scores = np.random.randint(50, 100, size=(5, 3))
subjects = ['语文', '数学', '英语']

print("成绩表：\n", scores)

# 1. 每个学生的总分
print("总分：", np.sum(scores, axis=1))

# 2. 每门课的平均分
print("平均分：", np.mean(scores, axis=0))

# 3. 最高分和最低分
print("最高分：", np.max(scores), "位置：", np.unravel_index(np.argmax(scores), scores.shape))
print("最低分：", np.min(scores))

# 4. 不及格（<60）的成绩替换为60
scores_adjusted = np.where(scores < 60, 60, scores)
print("调整后：\n", scores_adjusted)

# 5. 按总分排名（降序）
total = np.sum(scores, axis=1)
rank = np.argsort(total)[::-1]
print("排名（学生索引）：", rank)
```

### 练习3：图像模拟（选做）
```python
# 创建一个 100x100 的灰度"图像"
img = np.random.randint(0, 256, size=(100, 100), dtype=np.uint8)

# 1. 将图像上下翻转
flipped = img[::-1, :]

# 2. 裁剪中心 50x50 区域
cropped = img[25:75, 25:75]

# 3. 将图像二值化（>128设为255，否则设为0）
binary = np.where(img > 128, 255, 0).astype(np.uint8)

# 4. 计算图像的均值和标准差
print(f"均值: {np.mean(img):.1f}, 标准差: {np.std(img):.1f}")
```

---

## 速查表

| 操作 | 代码 |
|------|------|
| 创建数组 | `np.array()`, `np.zeros()`, `np.ones()`, `np.arange()` |
| 随机数组 | `np.random.rand()`, `np.random.randint()` |
| 形状 | `.shape`, `.reshape()`, `.T`, `.flatten()` |
| 拼接 | `np.vstack()`, `np.hstack()`, `np.concatenate()` |
| 运算 | `+`, `-`, `*`, `/`, `@`(矩阵乘), `**` |
| 统计 | `np.sum()`, `np.mean()`, `np.std()`, `np.max()` |
| 索引 | `a[0]`, `a[1:3]`, `a[a>5]`, `a[[1,3]]` |
| 排序 | `np.sort()`, `np.argsort()` |
| 条件 | `np.where(cond, x, y)` |
