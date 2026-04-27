"""5.2 NLP文本预处理、词向量基础 练习题"""
import numpy as np
import re


def exercise1():
    """练习1：文本预处理流程"""
    print("--- 练习1：文本预处理 ---\n")

    texts = [
        "  I Love Machine Learning! It's AMAZING!!!  ",
        "The cats are running quickly in the gardens.",
        "Python3.11 was released on 2022-10-24.",
        "Dr. Smith earned $5,000 from the project #AI.",
    ]

    for i, text in enumerate(texts):
        print(f"  原文{i+1}: {text}")

        # 1. 去除首尾空格
        cleaned = text.strip()

        # 2. 转小写
        cleaned = cleaned.lower()

        # 3. 去除特殊字符（保留字母、数字、空格）
        cleaned = re.sub(r'[^a-z0-9\s]', '', cleaned)

        # 4. 去除多余空格
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()

        # 5. 分词
        tokens = cleaned.split()

        # 6. 去停用词
        stop_words = {'i', 'the', 'is', 'it', 'a', 'an', 'are', 'in', 'on', 'was', 'from', 'its'}
        tokens_filtered = [w for w in tokens if w not in stop_words]

        print(f"  处理后: {tokens_filtered}")
        print()


def exercise2():
    """练习2：手动实现词袋模型"""
    print("--- 练习2：词袋模型 ---\n")

    docs = [
        "I love machine learning",
        "I love deep learning",
        "machine learning is great",
        "deep learning is powerful"
    ]

    # 1. 构建词表
    vocab = set()
    for doc in docs:
        vocab.update(doc.lower().split())
    vocab = sorted(vocab)
    word_to_idx = {word: i for i, word in enumerate(vocab)}

    print(f"  词表({len(vocab)}个词): {vocab}")

    # 2. 构建词袋矩阵
    bow_matrix = np.zeros((len(docs), len(vocab)), dtype=int)
    for i, doc in enumerate(docs):
        for word in doc.lower().split():
            bow_matrix[i, word_to_idx[word]] += 1

    print(f"\n  词袋矩阵:")
    print(f"  {'':>35}", end="")
    for w in vocab:
        print(f"{w:>10}", end="")
    print()
    for i, doc in enumerate(docs):
        print(f"  {doc:>35}", end="")
        for j in range(len(vocab)):
            print(f"{bow_matrix[i,j]:>10}", end="")
        print()


def exercise3():
    """练习3：手动实现TF-IDF"""
    print("--- 练习3：TF-IDF ---\n")

    docs = [
        "the cat sat on the mat",
        "the dog sat on the log",
        "cats and dogs are friends"
    ]

    # 分词
    tokenized = [doc.lower().split() for doc in docs]

    # 构建词表
    vocab = sorted(set(w for doc in tokenized for w in doc))
    n_docs = len(docs)

    # 计算 TF
    tf_matrix = np.zeros((n_docs, len(vocab)))
    for i, doc in enumerate(tokenized):
        for word in doc:
            j = vocab.index(word)
            tf_matrix[i, j] += 1
        tf_matrix[i] /= len(doc)  # 归一化

    # 计算 IDF
    idf = np.zeros(len(vocab))
    for j, word in enumerate(vocab):
        df = sum(1 for doc in tokenized if word in doc)
        idf[j] = np.log(n_docs / (df + 1)) + 1  # 平滑

    # TF-IDF
    tfidf_matrix = tf_matrix * idf

    print(f"  高TF-IDF词（各文档中最重要的词）:")
    for i, doc in enumerate(docs):
        top_indices = np.argsort(tfidf_matrix[i])[::-1][:3]
        top_words = [(vocab[j], tfidf_matrix[i, j]) for j in top_indices]
        print(f"  文档{i+1}: {top_words}")


def exercise4():
    """练习4：余弦相似度"""
    print("--- 练习4：余弦相似度 ---\n")

    def cosine_similarity(a, b):
        dot = np.dot(a, b)
        norm = np.linalg.norm(a) * np.linalg.norm(b)
        return dot / norm if norm > 0 else 0

    # 模拟词向量（简化）
    words = {
        '猫': np.array([0.8, 0.2, 0.1, 0.9]),
        '狗': np.array([0.7, 0.3, 0.2, 0.85]),
        '汽车': np.array([0.1, 0.9, 0.8, 0.1]),
        '卡车': np.array([0.15, 0.85, 0.9, 0.12]),
        '国王': np.array([0.5, 0.5, 0.3, 0.4]),
    }

    print("  词向量余弦相似度:")
    word_list = list(words.keys())
    # 打印表头
    print(f"  {'':>6}", end="")
    for w in word_list:
        print(f"{w:>8}", end="")
    print()

    for w1 in word_list:
        print(f"  {w1:>6}", end="")
        for w2 in word_list:
            sim = cosine_similarity(words[w1], words[w2])
            print(f"{sim:>8.3f}", end="")
        print()

    print(f"\n  观察：")
    print(f"  猫-狗 相似度: {cosine_similarity(words['猫'], words['狗']):.3f}（都是动物）")
    print(f"  猫-汽车 相似度: {cosine_similarity(words['猫'], words['汽车']):.3f}（不相关）")
    print(f"  汽车-卡车 相似度: {cosine_similarity(words['汽车'], words['卡车']):.3f}（都是车辆）")


def exercise5():
    """练习5：中文文本处理与分类"""
    print("--- 练习5：中文情感分析（简化版）---\n")

    # 简化版中文分词（按字符级别）
    texts = [
        "这个产品非常好用",
        "质量很差退货了",
        "超级喜欢推荐购买",
        "不好用很失望",
        "性价比很高值得",
        "再也不会买了",
        "物美价廉好评",
        "做工粗糙差评",
    ]
    labels = [1, 0, 1, 0, 1, 0, 1, 0]

    # 构建字符级词表
    vocab = sorted(set(c for t in texts for c in t))
    char_to_idx = {c: i for i, c in enumerate(vocab)}

    # 字符级词袋
    X = np.zeros((len(texts), len(vocab)))
    for i, text in enumerate(texts):
        for c in text:
            X[i, char_to_idx[c]] += 1

    # 简单感知机分类
    np.random.seed(42)
    w = np.random.randn(len(vocab)) * 0.01
    b = 0.0
    lr = 0.1
    y = np.array(labels)

    for epoch in range(100):
        z = X @ w + b
        pred = 1 / (1 + np.exp(-z))  # sigmoid
        loss = -np.mean(y * np.log(pred + 1e-8) + (1 - y) * np.log(1 - pred + 1e-8))

        dw = X.T @ (pred - y) / len(y)
        db = np.mean(pred - y)
        w -= lr * dw
        b -= lr * db

    # 测试
    print("  训练结果:")
    z = X @ w + b
    pred = (1 / (1 + np.exp(-z)) > 0.5).astype(int)
    for text, true, p in zip(texts, labels, pred):
        label = "正面" if true == 1 else "负面"
        pred_label = "正面" if p == 1 else "负面"
        match = "✓" if true == p else "✗"
        print(f"  {match} {text:<12} 真实:{label} 预测:{pred_label}")

    acc = np.mean(pred == y)
    print(f"\n  准确率: {acc:.2%}")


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
