# 4.30 今日学习：机器学习入门、梯度下降法

## 学习目标
1. 理解机器学习的基本概念与分类
2. 掌握监督学习、无监督学习、强化学习的区别
3. 理解模型训练的基本流程
4. 掌握损失函数的概念
5. 深入理解梯度下降法的原理与变体
6. 能用 Python 实现简单的梯度下降

---

## 一、机器学习简介

### 1.1 什么是机器学习
机器学习是让计算机从**数据**中自动学习**规律**，而不是通过显式编程来完成任务。

```
传统编程：规则 + 数据 → 结果
机器学习：数据 + 结果 → 规则（模型）
```

### 1.2 机器学习三大类

| 类别 | 定义 | 示例 |
|------|------|------|
| 监督学习 | 有标签数据（知道正确答案） | 预测房价、垃圾邮件分类 |
| 无监督学习 | 无标签数据（发现隐藏结构） | 客户分群、异常检测 |
| 强化学习 | 通过奖惩学习策略 | 游戏AI、机器人控制 |

### 1.3 监督学习的两类任务

| 任务 | 输出 | 示例 |
|------|------|------|
| 回归（Regression） | 连续值 | 预测房价、温度 |
| 分类（Classification） | 离散类别 | 垃圾邮件/正常、猫/狗识别 |

---

## 二、机器学习基本流程

```
1. 收集数据
   ↓
2. 数据预处理（清洗、特征工程）
   ↓
3. 划分训练集/测试集
   ↓
4. 选择模型
   ↓
5. 训练模型（拟合数据）
   ↓
6. 评估模型（测试集上的表现）
   ↓
7. 调优（调整超参数）
   ↓
8. 部署上线
```

### 2.1 训练集与测试集
```python
from sklearn.model_selection import train_test_split

# 通常 80% 训练，20% 测试
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
```

### 2.2 过拟合与欠拟合

| 问题 | 表现 | 原因 | 解决 |
|------|------|------|------|
| 欠拟合 | 训练集和测试集都表现差 | 模型太简单 | 增加特征、用更复杂模型 |
| 过拟合 | 训练集好、测试集差 | 模型太复杂，记住了噪声 | 正则化、增加数据、简化模型 |

```
       误差
        │
   高   │  欠拟合          过拟合
        │  ╲              ╱
        │   ╲   刚好合适  ╱
   低   │    ╲──────────╱
        │
        └──────────────────── 模型复杂度
```

---

## 三、损失函数（Loss Function）

损失函数衡量模型预测值与真实值之间的差距，训练的目标就是**最小化损失函数**。

### 3.1 均方误差（MSE）— 回归任务
```
MSE = (1/n) × Σ(y_预测 - y_真实)²
```

```python
import numpy as np

y_true = np.array([3, 5, 2, 7])
y_pred = np.array([2.5, 5.5, 2.1, 6.8])

mse = np.mean((y_pred - y_true) ** 2)
print(f"MSE = {mse}")  # 0.1475
```

### 3.2 交叉熵损失 — 分类任务
```
对于二分类：
Loss = -[y×log(p) + (1-y)×log(1-p)]

y=1（正类）时：Loss = -log(p)   → p越接近1，损失越小
y=0（负类）时：Loss = -log(1-p) → p越接近0，损失越小
```

### 3.3 损失函数 vs 代价函数
- **损失函数（Loss）**：单个样本的误差
- **代价函数（Cost）**：所有样本损失的平均值
- 实际中经常混用

---

## 四、梯度下降法（Gradient Descent）

### 4.1 直观理解
想象你站在山上，被蒙住眼睛，要走到山谷最低点：
1. 感受脚下的坡度（计算梯度）
2. 朝最陡的下坡方向走一步（更新参数）
3. 重复直到走到谷底（损失最小）

### 4.2 数学表达
```
参数更新公式：
θ_new = θ_old - α × ∂L/∂θ

θ     = 模型参数（要学习的值）
α     = 学习率（步长）
∂L/∂θ = 损失函数对参数的梯度（方向和陡峭程度）
```

### 4.3 一维示例
```
目标：最小化 f(x) = x²
导数：f'(x) = 2x

从 x=5 开始，学习率 α=0.1：
  第1步：x = 5 - 0.1 × 2×5 = 5 - 1 = 4
  第2步：x = 4 - 0.1 × 2×4 = 4 - 0.8 = 3.2
  第3步：x = 3.2 - 0.1 × 2×3.2 = 3.2 - 0.64 = 2.56
  ...
  最终：x → 0（最小值点）
```

### 4.4 学习率的影响

```
学习率太大：                学习率太小：              学习率合适：
    ╱╲    ╱╲                 ·                      ╲
   ╱  ╲  ╱  ╲               ·                       ╲
  ╱    ╲╱    ╲              ·                         ╲
 发散，永远到不了底部     收敛太慢，浪费时间          稳定下降到最低点
```

### 4.5 三种梯度下降变体

| 变体 | 每次用多少数据 | 特点 |
|------|--------------|------|
| 批量梯度下降（BGD） | 全部数据 | 准确但慢 |
| 随机梯度下降（SGD） | 1个样本 | 快但震荡大 |
| 小批量梯度下降（Mini-batch） | 一批数据（如32/64） | 折中，最常用 |

---

## 五、线性回归与梯度下降

### 5.1 线性回归模型
```
y = w × x + b

w = 权重（weight）
b = 偏置（bias）
目标：找到最优的 w 和 b，使预测值最接近真实值
```

### 5.2 梯度推导
```
损失函数：L = (1/2n) × Σ(w×x_i + b - y_i)²

对 w 求梯度：∂L/∂w = (1/n) × Σ(w×x_i + b - y_i) × x_i
对 b 求梯度：∂L/∂b = (1/n) × Σ(w×x_i + b - y_i)
```

### 5.3 Python 实现
```python
import numpy as np

# 生成模拟数据：y = 3x + 2 + 噪声
np.random.seed(42)
X = np.random.rand(100)
y = 3 * X + 2 + np.random.randn(100) * 0.3

# 初始化参数
w = 0.0
b = 0.0
learning_rate = 0.1
epochs = 100

# 梯度下降
for epoch in range(epochs):
    # 预测
    y_pred = w * X + b

    # 计算梯度
    dw = np.mean((y_pred - y) * X)
    db = np.mean(y_pred - y)

    # 更新参数
    w = w - learning_rate * dw
    b = b - learning_rate * db

    # 每10轮打印
    if (epoch + 1) % 10 == 0:
        loss = np.mean((y_pred - y) ** 2)
        print(f"Epoch {epoch+1}: w={w:.4f}, b={b:.4f}, loss={loss:.4f}")

print(f"\n最终结果：y = {w:.4f}x + {b:.4f}")
print(f"真实关系：y = 3x + 2")
```

---

## 六、多维梯度下降

### 6.1 多特征线性回归
```
y = w1×x1 + w2×x2 + ... + wn×xn + b

向量形式：y = W·X + b
```

### 6.2 向量化实现
```python
import numpy as np

# 生成多特征数据
np.random.seed(42)
n_samples, n_features = 200, 3
X = np.random.randn(n_samples, n_features)
true_w = np.array([2.0, -1.5, 3.0])
true_b = 1.0
y = X @ true_w + true_b + np.random.randn(n_samples) * 0.5

# 初始化
w = np.zeros(n_features)
b = 0.0
lr = 0.01
epochs = 200

for epoch in range(epochs):
    # 预测
    y_pred = X @ w + b

    # 梯度
    error = y_pred - y
    dw = (X.T @ error) / n_samples
    db = np.mean(error)

    # 更新
    w -= lr * dw
    b -= lr * db

    if (epoch + 1) % 50 == 0:
        loss = np.mean(error ** 2)
        print(f"Epoch {epoch+1}: loss={loss:.4f}")

print(f"\n学到的权重：{w}")
print(f"真实权重：  {true_w}")
print(f"学到的偏置：{b:.4f}")
print(f"真实偏置：  {true_b}")
```

---

## 七、优化器（了解）

梯度下降有很多改进版本：

| 优化器 | 特点 |
|--------|------|
| SGD | 基础随机梯度下降 |
| Momentum | 加入"动量"，加速收敛 |
| Adam | 自适应学习率，最常用 |
| AdaGrad | 对稀疏特征友好 |
| RMSProp | 解决AdaGrad学习率衰减问题 |

```python
# 使用 sklearn 的现成实现
from sklearn.linear_model import SGDRegressor

model = SGDRegressor(learning_rate='constant', eta0=0.01, max_iter=1000)
model.fit(X, y)
print(f"权重：{model.coef_}")
print(f"偏置：{model.intercept_}")
```

---

## 速查表

| 概念 | 说明 |
|------|------|
| 监督学习 | 有标签数据，学习输入→输出的映射 |
| 回归 | 预测连续值 |
| 分类 | 预测离散类别 |
| 损失函数 | 衡量预测与真实的差距 |
| MSE | 均方误差，回归常用 |
| 交叉熵 | 分类常用 |
| 梯度下降 | θ = θ - α × ∇L |
| 学习率 | 步长，太大发散，太小太慢 |
| 过拟合 | 训练好测试差，模型太复杂 |
| 欠拟合 | 都差，模型太简单 |
