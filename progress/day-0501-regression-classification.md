# 5.1 今日学习：回归/分类模型、模型评价指标

## 学习目标
1. 掌握线性回归与多项式回归
2. 理解逻辑回归的原理（分类模型）
3. 了解决策树和KNN基础
4. 掌握回归模型评价指标（MSE、R²）
5. 掌握分类模型评价指标（准确率、精确率、召回率、F1）
6. 理解混淆矩阵

---

## 一、线性回归（Linear Regression）

### 1.1 原理
```
y = w₁x₁ + w₂x₂ + ... + wₙxₙ + b

目标：找到最优的 w 和 b，使预测值与真实值的误差最小
方法：最小二乘法 或 梯度下降
```

### 1.2 sklearn 实现
```python
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
import numpy as np

# 生成数据
np.random.seed(42)
X = np.random.rand(100, 1) * 10
y = 2.5 * X.squeeze() + 3 + np.random.randn(100) * 2

# 划分数据
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 训练
model = LinearRegression()
model.fit(X_train, y_train)

# 预测
y_pred = model.predict(X_test)

print(f"权重 w: {model.coef_[0]:.4f}")
print(f"偏置 b: {model.intercept_:.4f}")
print(f"真实关系: y = 2.5x + 3")
```

### 1.3 多项式回归
当数据不是线性关系时，可以增加多项式特征：

```python
from sklearn.preprocessing import PolynomialFeatures

# 生成非线性数据
X = np.random.rand(100, 1) * 6
y = 0.5 * X.squeeze()**2 - 2 * X.squeeze() + 3 + np.random.randn(100) * 0.5

# 创建多项式特征 (x → x, x²)
poly = PolynomialFeatures(degree=2)
X_poly = poly.fit_transform(X)

# 用线性回归拟合多项式特征
model = LinearRegression()
model.fit(X_poly, y)
```

---

## 二、逻辑回归（Logistic Regression）

### 2.1 原理
虽然名字叫"回归"，但逻辑回归是一个**分类模型**。

```
线性回归输出：z = w·x + b     （值域：-∞ ~ +∞）
                ↓
Sigmoid 函数：p = 1/(1+e^(-z))  （值域：0 ~ 1）
                ↓
判断类别：p > 0.5 → 正类，否则 → 负类
```

### 2.2 Sigmoid 函数
```
        1.0 ─────────────────────/──────
                               /
        0.5 ─ ─ ─ ─ ─ ─ ─ ─ /─ ─ ─ ─ ─
                           /
        0.0 ─────────/──────────────────
                    -4  -2   0   2   4
```
- 输入大正数 → 输出接近 1
- 输入大负数 → 输出接近 0
- 输入 0 → 输出 0.5

### 2.3 sklearn 实现
```python
from sklearn.linear_model import LogisticRegression
from sklearn.datasets import load_iris

# 加载鸢尾花数据集（经典分类数据集）
iris = load_iris()
X = iris.data[:, :2]  # 只取前两个特征
y = (iris.target == 0).astype(int)  # 二分类：是否是第0类

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = LogisticRegression()
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
print(f"准确率: {model.score(X_test, y_test):.4f}")
```

---

## 三、决策树（Decision Tree）

### 3.1 原理
通过一系列 if-else 条件分割数据：
```
              年龄 > 30?
             /        \
          是            否
         /                \
    收入 > 5万?         已婚?
    /      \           /    \
  买       不买       买    不买
```

### 3.2 sklearn 实现
```python
from sklearn.tree import DecisionTreeClassifier

model = DecisionTreeClassifier(max_depth=3, random_state=42)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)
print(f"准确率: {model.score(X_test, y_test):.4f}")
```

---

## 四、KNN（K近邻）

### 4.1 原理
- 找到与新样本最近的 K 个邻居
- 投票决定新样本的类别（分类）或取均值（回归）
- 不需要训练，直接用数据预测

### 4.2 sklearn 实现
```python
from sklearn.neighbors import KNeighborsClassifier

model = KNeighborsClassifier(n_neighbors=5)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)
print(f"准确率: {model.score(X_test, y_test):.4f}")
```

---

## 五、回归模型评价指标

### 5.1 MSE（均方误差）
```
MSE = (1/n) × Σ(y_pred - y_true)²

值越小越好，对大误差惩罚重
```

### 5.2 RMSE（均方根误差）
```
RMSE = √MSE

与原数据同单位，更直观
```

### 5.3 MAE（平均绝对误差）
```
MAE = (1/n) × Σ|y_pred - y_true|

对异常值不敏感
```

### 5.4 R²（决定系数）
```
R² = 1 - Σ(y_true - y_pred)² / Σ(y_true - y_mean)²

R² = 1：完美预测
R² = 0：和直接用均值预测一样差
R² < 0：比均值还差
```

### 5.5 Python 实现
```python
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import numpy as np

y_true = np.array([3, 5, 2.5, 7])
y_pred = np.array([2.8, 5.2, 2.3, 6.5])

print(f"MSE:  {mean_squared_error(y_true, y_pred):.4f}")
print(f"RMSE: {np.sqrt(mean_squared_error(y_true, y_pred)):.4f}")
print(f"MAE:  {mean_absolute_error(y_true, y_pred):.4f}")
print(f"R²:   {r2_score(y_true, y_pred):.4f}")
```

---

## 六、分类模型评价指标

### 6.1 混淆矩阵

```
                    预测
                正类    负类
实际  正类 │   TP    │   FN   │
      负类 │   FP    │   TN   │

TP（True Positive）：真正例，预测正确的正类
FP（False Positive）：假正例，把负类错判为正类
FN（False Negative）：假负例，把正类错判为负类
TN（True Negative）：真负例，预测正确的负类
```

### 6.2 准确率（Accuracy）
```
Accuracy = (TP + TN) / (TP + FP + FN + TN)

所有样本中预测正确的比例
问题：数据不平衡时不可靠（99%正常1%异常，全判正常准确率99%）
```

### 6.3 精确率（Precision）
```
Precision = TP / (TP + FP)

预测为正类的样本中，有多少真的是正类
关注点：不要误报（如垃圾邮件检测，不要把正常邮件判为垃圾）
```

### 6.4 召回率（Recall）
```
Recall = TP / (TP + FN)

所有真正的正类中，有多少被找出来了
关注点：不要漏报（如癌症检测，不能漏掉真正的患者）
```

### 6.5 F1 分数
```
F1 = 2 × (Precision × Recall) / (Precision + Recall)

精确率和召回率的调和平均数
当两者都高时 F1 才高
```

### 6.6 Python 实现
```python
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, classification_report
)

y_true = [1, 1, 0, 1, 0, 1, 0, 0, 1, 0]
y_pred = [1, 0, 0, 1, 0, 1, 1, 0, 1, 0]

print(f"准确率:   {accuracy_score(y_true, y_pred):.4f}")
print(f"精确率:   {precision_score(y_true, y_pred):.4f}")
print(f"召回率:   {recall_score(y_true, y_pred):.4f}")
print(f"F1分数:   {f1_score(y_true, y_pred):.4f}")

print("\n混淆矩阵:")
print(confusion_matrix(y_true, y_pred))

print("\n详细报告:")
print(classification_report(y_true, y_pred, target_names=['负类', '正类']))
```

### 6.7 ROC 曲线与 AUC

```python
from sklearn.metrics import roc_auc_score

# AUC：ROC曲线下面积，越接近1越好
# 0.5 = 随机猜，1.0 = 完美分类
y_prob = model.predict_proba(X_test)[:, 1]  # 预测为正类的概率
auc = roc_auc_score(y_test, y_prob)
print(f"AUC: {auc:.4f}")
```

---

## 七、多分类评价

```python
from sklearn.datasets import load_iris
from sklearn.metrics import classification_report

iris = load_iris()
X_train, X_test, y_train, y_test = train_test_split(
    iris.data, iris.target, test_size=0.2, random_state=42
)

model = LogisticRegression(max_iter=200)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)

print(classification_report(y_test, y_pred, target_names=iris.target_names))

# macro avg：各类指标的简单平均（不考虑类别数量）
# weighted avg：按类别样本数加权平均
```

---

## 速查表

### 回归指标
| 指标 | 公式 | 越X越好 |
|------|------|---------|
| MSE | mean((y_pred-y_true)²) | 越小 |
| RMSE | √MSE | 越小 |
| MAE | mean(\|y_pred-y_true\|) | 越小 |
| R² | 1 - SS_res/SS_tot | 越接近1 |

### 分类指标
| 指标 | 公式 | 关注点 |
|------|------|--------|
| Accuracy | (TP+TN)/总数 | 整体正确率 |
| Precision | TP/(TP+FP) | 不要误报 |
| Recall | TP/(TP+FN) | 不要漏报 |
| F1 | 2×P×R/(P+R) | 综合指标 |
| AUC | ROC曲线面积 | 模型排序能力 |
