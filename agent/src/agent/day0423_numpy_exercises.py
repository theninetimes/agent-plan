"""4.23 NumPy 练习题"""
import numpy as np


def exercise1():
    """练习1：基础操作"""
    # 1. 创建一个 5x5 的随机整数矩阵（范围1~100）
    np.random.seed(42)
    m = np.random.randint(1, 101, size=(5, 5))
    print("矩阵：")
    print(m)

    # 2. 计算每行的和
    print("\n每行的和：", np.sum(m, axis=1))

    # 3. 计算每列的均值
    print("每列的均值：", np.mean(m, axis=0))

    # 4. 找出大于50的元素
    print("大于50的元素：", m[m > 50])

    # 5. 将矩阵转置并与原矩阵做矩阵乘法
    result = m.T @ m
    print("\n转置乘积：")
    print(result)


def exercise2():
    """练习2：数据处理模拟 - 学生成绩分析"""
    np.random.seed(42)
    scores = np.random.randint(50, 100, size=(5, 3))
    subjects = ["语文", "数学", "英语"]

    print("成绩表：")
    print(f"{'':>6} {subjects[0]:>6} {subjects[1]:>6} {subjects[2]:>6}")
    for i, row in enumerate(scores):
        print(f"{f'学生{i+1}':>6} {row[0]:>6} {row[1]:>6} {row[2]:>6}")

    # 1. 每个学生的总分
    print("\n总分：", np.sum(scores, axis=1))

    # 2. 每门课的平均分
    print("平均分：", np.mean(scores, axis=0))

    # 3. 最高分和最低分
    max_pos = np.unravel_index(np.argmax(scores), scores.shape)
    print(f"最高分：{np.max(scores)}（学生{max_pos[0]+1}的{subjects[max_pos[1]]}）")
    print(f"最低分：{np.min(scores)}")

    # 4. 不及格（<60）的成绩替换为60
    scores_adjusted = np.where(scores < 60, 60, scores)
    print("\n调整后成绩：")
    print(scores_adjusted)

    # 5. 按总分排名（降序）
    total = np.sum(scores, axis=1)
    rank = np.argsort(total)[::-1]
    print("\n排名：")
    for i, idx in enumerate(rank):
        print(f"  第{i+1}名：学生{idx+1}（总分{total[idx]}）")


def exercise3():
    """练习3：图像模拟"""
    np.random.seed(42)
    img = np.random.randint(0, 256, size=(100, 100), dtype=np.uint8)

    # 1. 上下翻转
    flipped = img[::-1, :]
    print(f"原图左上角: {img[0, 0]}, 翻转后左上角: {flipped[0, 0]}")

    # 2. 裁剪中心 50x50
    cropped = img[25:75, 25:75]
    print(f"裁剪后形状: {cropped.shape}")

    # 3. 二值化
    binary = np.where(img > 128, 255, 0).astype(np.uint8)
    print(f"二值化后唯一值: {np.unique(binary)}")

    # 4. 统计信息
    print(f"均值: {np.mean(img):.1f}, 标准差: {np.std(img):.1f}")


if __name__ == "__main__":
    print("=" * 50)
    print("练习1：基础操作")
    print("=" * 50)
    exercise1()

    print("\n" + "=" * 50)
    print("练习2：学生成绩分析")
    print("=" * 50)
    exercise2()

    print("\n" + "=" * 50)
    print("练习3：图像模拟")
    print("=" * 50)
    exercise3()
