"""4.30 机器学习入门、梯度下降法 练习题"""
import numpy as np


def exercise1():
    """练习1：手动实现一维梯度下降"""
    print("--- 练习1：一维梯度下降 ---\n")

    # 最小化 f(x) = (x-3)² + 2
    # 导数 f'(x) = 2(x-3)
    # 最优解 x=3, f(3)=2

    x = 10.0  # 初始值
    lr = 0.1
    history = []

    for i in range(50):
        grad = 2 * (x - 3)
        x = x - lr * grad
        f_x = (x - 3) ** 2 + 2
        history.append((x, f_x))

        if (i + 1) % 10 == 0:
            print(f"  第{i+1}步: x={x:.6f}, f(x)={f_x:.6f}")

    print(f"\n  最终: x={x:.6f}（理论最优: 3.0）")
    print(f"  最终: f(x)={history[-1][1]:.6f}（理论最优: 2.0）")


def exercise2():
    """练习2：学习率对比实验"""
    print("--- 练习2：学习率对比 ---\n")

    def gradient_descent(lr, x0=10.0, steps=20):
        x = x0
        for _ in range(steps):
            grad = 2 * (x - 3)
            x = x - lr * grad
        return x, (x - 3) ** 2 + 2

    learning_rates = [0.001, 0.01, 0.1, 0.5, 0.9, 1.0, 1.1]

    for lr in learning_rates:
        x_final, f_final = gradient_descent(lr)
        status = "收敛" if abs(x_final - 3) < 0.1 else ("发散" if abs(x_final) > 100 else "未收敛")
        print(f"  lr={lr:<5} → x={x_final:>12.4f}, f(x)={f_final:>12.4f}  [{status}]")


def exercise3():
    """练习3：线性回归 - 梯度下降实现"""
    print("--- 练习3：线性回归梯度下降 ---\n")

    # 生成数据 y = 3x + 2 + noise
    np.random.seed(42)
    n = 100
    X = np.random.rand(n)
    y = 3 * X + 2 + np.random.randn(n) * 0.3

    # 梯度下降
    w, b = 0.0, 0.0
    lr = 0.1
    epochs = 200
    losses = []

    for epoch in range(epochs):
        y_pred = w * X + b
        loss = np.mean((y_pred - y) ** 2)
        losses.append(loss)

        dw = 2 * np.mean((y_pred - y) * X)
        db = 2 * np.mean(y_pred - y)

        w -= lr * dw
        b -= lr * db

        if (epoch + 1) % 50 == 0:
            print(f"  Epoch {epoch+1}: w={w:.4f}, b={b:.4f}, loss={loss:.4f}")

    print(f"\n  学到: y = {w:.4f}x + {b:.4f}")
    print(f"  真实: y = 3.0000x + 2.0000")
    print(f"  损失从 {losses[0]:.4f} 降到 {losses[-1]:.4f}")


def exercise4():
    """练习4：多变量线性回归"""
    print("--- 练习4：多变量线性回归 ---\n")

    # 生成 y = 2*x1 - 1.5*x2 + 3*x3 + 1
    np.random.seed(42)
    n = 200
    X = np.random.randn(n, 3)
    true_w = np.array([2.0, -1.5, 3.0])
    true_b = 1.0
    y = X @ true_w + true_b + np.random.randn(n) * 0.5

    # 向量化梯度下降
    w = np.zeros(3)
    b = 0.0
    lr = 0.01

    for epoch in range(500):
        y_pred = X @ w + b
        error = y_pred - y

        dw = (2 / n) * (X.T @ error)
        db = (2 / n) * np.sum(error)

        w -= lr * dw
        b -= lr * db

        if (epoch + 1) % 100 == 0:
            loss = np.mean(error ** 2)
            print(f"  Epoch {epoch+1}: loss={loss:.4f}")

    print(f"\n  学到的权重: {w.round(4)}")
    print(f"  真实的权重: {true_w}")
    print(f"  学到的偏置: {b:.4f}")
    print(f"  真实的偏置: {true_b}")


def exercise5():
    """练习5：Mini-batch 梯度下降"""
    print("--- 练习5：Mini-batch 梯度下降 ---\n")

    np.random.seed(42)
    n = 1000
    X = np.random.rand(n)
    y = 3 * X + 2 + np.random.randn(n) * 0.3

    def train(batch_size, epochs=50):
        w, b = 0.0, 0.0
        lr = 0.1
        final_loss = 0

        for epoch in range(epochs):
            indices = np.random.permutation(n)
            for start in range(0, n, batch_size):
                idx = indices[start:start + batch_size]
                X_batch = X[idx]
                y_batch = y[idx]

                y_pred = w * X_batch + b
                dw = 2 * np.mean((y_pred - y_batch) * X_batch)
                db = 2 * np.mean(y_pred - y_batch)

                w -= lr * dw
                b -= lr * db

            final_loss = np.mean((w * X + b - y) ** 2)

        return w, b, final_loss

    # 对比不同 batch size
    batch_sizes = [1, 16, 64, 256, 1000]
    for bs in batch_sizes:
        w, b, loss = train(bs)
        name = "SGD" if bs == 1 else ("BGD" if bs == 1000 else f"Mini-batch({bs})")
        print(f"  {name:>20}: w={w:.4f}, b={b:.4f}, loss={loss:.4f}")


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
