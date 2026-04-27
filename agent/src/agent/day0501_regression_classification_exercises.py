"""5.1 回归/分类模型、模型评价指标 练习题"""
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import PolynomialFeatures
from sklearn.metrics import (
    mean_squared_error, mean_absolute_error, r2_score,
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report, roc_auc_score
)
from sklearn.datasets import load_iris, load_wine


def exercise1():
    """练习1：线性回归 - 房价预测模拟"""
    print("--- 练习1：线性回归 ---\n")

    np.random.seed(42)
    n = 200
    area = np.random.uniform(50, 200, n)         # 面积
    rooms = np.random.randint(1, 6, n)            # 房间数
    age = np.random.uniform(0, 30, n)             # 房龄
    price = 50 * area + 100 * rooms - 20 * age + 5000 + np.random.randn(n) * 500

    X = np.column_stack([area, rooms, age])
    y = price

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = LinearRegression()
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    print(f"  权重: 面积={model.coef_[0]:.2f}, 房间数={model.coef_[1]:.2f}, 房龄={model.coef_[2]:.2f}")
    print(f"  偏置: {model.intercept_:.2f}")
    print(f"\n  回归指标:")
    print(f"    MSE:  {mean_squared_error(y_test, y_pred):.2f}")
    print(f"    RMSE: {np.sqrt(mean_squared_error(y_test, y_pred)):.2f}")
    print(f"    MAE:  {mean_absolute_error(y_test, y_pred):.2f}")
    print(f"    R²:   {r2_score(y_test, y_pred):.4f}")


def exercise2():
    """练习2：多项式回归 vs 线性回归"""
    print("--- 练习2：多项式回归 ---\n")

    np.random.seed(42)
    X = np.random.uniform(-3, 3, 100).reshape(-1, 1)
    y = 0.5 * X.squeeze() ** 3 - 2 * X.squeeze() ** 2 + X.squeeze() + 3 + np.random.randn(100) * 2

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    results = {}
    for degree in [1, 2, 3, 5, 10]:
        poly = PolynomialFeatures(degree=degree)
        X_train_poly = poly.fit_transform(X_train)
        X_test_poly = poly.transform(X_test)

        model = LinearRegression()
        model.fit(X_train_poly, y_train)

        train_r2 = r2_score(y_train, model.predict(X_train_poly))
        test_r2 = r2_score(y_test, model.predict(X_test_poly))
        results[degree] = (train_r2, test_r2)

        print(f"  degree={degree:>2}: 训练R²={train_r2:.4f}, 测试R²={test_r2:.4f}", end="")
        if train_r2 - test_r2 > 0.3:
            print("  ← 过拟合!")
        else:
            print()


def exercise3():
    """练习3：多模型分类对比"""
    print("--- 练习3：分类模型对比 ---\n")

    iris = load_iris()
    X_train, X_test, y_train, y_test = train_test_split(
        iris.data, iris.target, test_size=0.3, random_state=42
    )

    models = {
        "逻辑回归": LogisticRegression(max_iter=200),
        "决策树": DecisionTreeClassifier(max_depth=3, random_state=42),
        "KNN(k=5)": KNeighborsClassifier(n_neighbors=5),
        "KNN(k=3)": KNeighborsClassifier(n_neighbors=3),
    }

    print(f"  {'模型':<12} {'准确率':>8} {'Macro-F1':>10}")
    print(f"  {'-'*34}")
    for name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred, average='macro')
        print(f"  {name:<12} {acc:>8.4f} {f1:>10.4f}")


def exercise4():
    """练习4：混淆矩阵与详细指标"""
    print("--- 练习4：混淆矩阵分析 ---\n")

    # 模拟二分类：疾病检测
    np.random.seed(42)
    n = 200
    X = np.random.randn(n, 2)
    y = ((X[:, 0] + X[:, 1] + np.random.randn(n) * 0.5) > 0).astype(int)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)

    model = LogisticRegression()
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    cm = confusion_matrix(y_test, y_pred)
    print("  混淆矩阵:")
    print(f"              预测负  预测正")
    print(f"    实际负  [{cm[0,0]:>5} {cm[0,1]:>5}]")
    print(f"    实际正  [{cm[1,0]:>5} {cm[1,1]:>5}]")

    tn, fp, fn, tp = cm.ravel()
    print(f"\n  TP={tp}, FP={fp}, FN={fn}, TN={tn}")
    print(f"\n  准确率:   {accuracy_score(y_test, y_pred):.4f}")
    print(f"  精确率:   {precision_score(y_test, y_pred):.4f}")
    print(f"  召回率:   {recall_score(y_test, y_pred):.4f}")
    print(f"  F1分数:   {f1_score(y_test, y_pred):.4f}")
    print(f"  AUC:      {roc_auc_score(y_test, y_prob):.4f}")


def exercise5():
    """练习5：综合实战 - 葡萄酒分类"""
    print("--- 练习5：葡萄酒分类实战 ---\n")

    wine = load_wine()
    X_train, X_test, y_train, y_test = train_test_split(
        wine.data, wine.target, test_size=0.2, random_state=42
    )

    print(f"  数据集: {wine.data.shape[0]}样本, {wine.data.shape[1]}特征, {len(wine.target_names)}类")
    print(f"  类别: {list(wine.target_names)}")
    print(f"  训练集: {len(X_train)}, 测试集: {len(X_test)}")

    # 标准化
    from sklearn.preprocessing import StandardScaler
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # 训练最佳模型
    model = LogisticRegression(max_iter=1000)
    model.fit(X_train_scaled, y_train)
    y_pred = model.predict(X_test_scaled)

    print(f"\n  逻辑回归分类报告:")
    print(classification_report(y_test, y_pred, target_names=wine.target_names, digits=4))


if __name__ == "__main__":
    print("=" * 55)
    exercise1()
    print("\n" + "=" * 55)
    exercise2()
    print("\n" + "=" * 55)
    exercise3()
    print("\n" + "=" * 55)
    exercise4()
    print("\n" + "=" * 55)
    exercise5()
