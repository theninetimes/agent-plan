# 5.2 今日学习：NLP文本预处理、词向量基础

## 学习目标
1. 理解 NLP 的基本任务和挑战
2. 掌握文本预处理流程（分词、去停用词、词干化）
3. 理解词袋模型和 TF-IDF
4. 理解词向量（Word Embedding）的概念
5. 掌握 Word2Vec 的原理与使用
6. 了解预训练词向量

---

## 一、NLP 简介

### 1.1 什么是 NLP
NLP（Natural Language Processing，自然语言处理）是让计算机理解、生成人类语言的技术。

### 1.2 常见 NLP 任务

| 任务 | 示例 |
|------|------|
| 文本分类 | 垃圾邮件检测、情感分析 |
| 命名实体识别（NER） | 从文本中提取人名、地名 |
| 机器翻译 | 中文 → 英文 |
| 文本摘要 | 长文生成摘要 |
| 问答系统 | 根据问题生成回答 |
| 文本生成 | ChatGPT、写作助手 |

### 1.3 NLP 的挑战
- **歧义**："苹果"是水果还是公司？
- **一词多义**："打"人、"打"电话、"打"酱油
- **语序**："我吃鱼" vs "鱼吃我"
- **隐含信息**："今天天气真好"（可能是反话）

---

## 二、文本预处理

### 2.1 基本流程
```
原始文本
  ↓ 清洗（去HTML、特殊字符）
  ↓ 分词（Tokenization）
  ↓ 转小写
  ↓ 去停用词（the, is, a...）
  ↓ 词干化/词形还原
  ↓ 数值化表示
可以输入模型的向量
```

### 2.2 英文文本预处理
```python
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer, WordNetLemmatizer

# 下载必要资源（首次运行）
# nltk.download('punkt')
# nltk.download('stopwords')
# nltk.download('wordnet')

text = "The cats are running quickly! They've been playing in the garden since morning."

# 1. 清洗：去除特殊字符
text_clean = re.sub(r'[^a-zA-Z\s]', '', text)
print(f"清洗后: {text_clean}")

# 2. 转小写
text_lower = text_clean.lower()
print(f"小写后: {text_lower}")

# 3. 分词
tokens = word_tokenize(text_lower)
print(f"分词后: {tokens}")

# 4. 去停用词
stop_words = set(stopwords.words('english'))
tokens_filtered = [w for w in tokens if w not in stop_words]
print(f"去停用词: {tokens_filtered}")

# 5. 词干化（Stemming）— 粗暴截断
stemmer = PorterStemmer()
stems = [stemmer.stem(w) for w in tokens_filtered]
print(f"词干化: {stems}")
# running → run, playing → play

# 6. 词形还原（Lemmatization）— 还原为词典形式
lemmatizer = WordNetLemmatizer()
lemmas = [lemmatizer.lemmatize(w) for w in tokens_filtered]
print(f"词形还原: {lemmas}")
# cats → cat, are → are（需指定词性才更准确）
```

### 2.3 中文文本预处理
```python
import jieba

text = "我喜欢在北京的清华大学学习自然语言处理技术"

# 精确模式分词
words = jieba.lcut(text)
print(f"精确分词: {words}")
# ['我', '喜欢', '在', '北京', '的', '清华大学', '学习', '自然语言', '处理', '技术']

# 去停用词（中文停用词需自定义或下载）
stop_words = {'我', '在', '的', '了', '是', '也', '和', '与'}
words_filtered = [w for w in words if w not in stop_words]
print(f"去停用词: {words_filtered}")
```

---

## 三、文本数值化 — 词袋模型

### 3.1 词袋模型（Bag of Words）
将文本表示为词的频次向量，忽略词序。

```python
from sklearn.feature_extraction.text import CountVectorizer

docs = [
    "I love machine learning",
    "I love deep learning",
    "machine learning is great"
]

vectorizer = CountVectorizer()
X = vectorizer.fit_transform(docs)

print("词表:", vectorizer.get_feature_names_out())
print("词袋矩阵:")
print(X.toarray())
# 词表: ['deep' 'great' 'is' 'learning' 'love' 'machine']
#       [[0 0 0 1 1 1]    I love machine learning
#        [1 0 0 1 1 0]    I love deep learning
#        [0 1 1 1 0 1]]   machine learning is great
```

### 3.2 TF-IDF
TF-IDF = TF × IDF
- **TF（词频）**：词在文档中出现的频率
- **IDF（逆文档频率）**：词在多少文档中出现过（越少越重要）

```python
from sklearn.feature_extraction.text import TfidfVectorizer

vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(docs)

print("TF-IDF 矩阵:")
print(X.toarray().round(2))

# "learning" 出现在所有文档中 → IDF低，权重低
# "deep" 只在一个文档中 → IDF高，权重高
```

### 3.3 词袋模型的局限
- **忽略词序**："猫追狗" 和 "狗追猫" 向量相同
- **维度爆炸**：词表大时向量维度很高
- **语义缺失**："开心"和"快乐"没有关联
- **稀疏表示**：大部分位置是0

---

## 四、词向量（Word Embedding）

### 4.1 核心思想
将每个词映射为一个**低维稠密向量**，语义相近的词在向量空间中距离近。

```
词袋模型：  "猫" = [0, 0, 1, 0, 0, ...]   高维稀疏
词向量：    "猫" = [0.2, -0.5, 0.8, 0.1]   低维稠密

向量空间中：
  "猫" 和 "狗" 距离近（都是动物）
  "猫" 和 "汽车" 距离远
```

### 4.2 著名的类比关系
```
king - man + woman ≈ queen
paris - france + china ≈ beijing
```

### 4.3 Word2Vec

Word2Vec 有两种训练方式：
- **CBOW**：用上下文预测中心词（"我 喜欢 __ 苹果 和" → "吃"）
- **Skip-gram**：用中心词预测上下文（"吃" → "我", "喜欢", "苹果", "和"）

```python
from gensim.models import Word2Vec

# 准备语料（分词后的句子列表）
sentences = [
    ['我', '喜欢', '学习', '机器', '学习'],
    ['深度', '学习', '是', '机器', '学习', '的', '分支'],
    ['自然', '语言', '处理', '很', '有趣'],
    ['我', '喜欢', '自然', '语言', '处理'],
    ['神经网络', '是', '深度', '学习', '的', '基础'],
]

# 训练 Word2Vec
model = Word2Vec(
    sentences,
    vector_size=50,   # 词向量维度
    window=3,         # 上下文窗口大小
    min_count=1,      # 最小词频
    sg=1,             # 1=Skip-gram, 0=CBOW
    epochs=100
)

# 获取词向量
vector = model.wv['学习']
print(f"'学习' 的词向量（前10维）: {vector[:10]}")
print(f"向量维度: {len(vector)}")

# 找最相似的词
similar = model.wv.most_similar('学习', topn=5)
print(f"\n与'学习'最相似的词: {similar}")

# 计算两个词的相似度
sim = model.wv.similarity('机器', '深度')
print(f"\n'机器'和'深度'的相似度: {sim:.4f}")
```

### 4.4 使用预训练词向量
```python
import gensim.downloader as api

# 下载预训练模型（首次会下载）
# model = api.load('word2vec-google-news-300')  # 英文，300维

# 使用
# vector = model['king']
# similar = model.most_similar('king', topn=5)
# result = model.most_similar(positive=['king', 'woman'], negative=['man'], topn=1)
# print(result)  # [('queen', 0.71)]
```

---

## 五、其他词向量方法

### 5.1 GloVe
- 基于全局词共现矩阵
- 斯坦福出品
- 与 Word2Vec 效果相当

### 5.2 FastText
- Facebook 出品
- 基于字符 n-gram，能处理未见过的词
- "unhappiness" → "un", "hap", "app", "ppi", "pin", "ine", "nes", "ess"

```python
from gensim.models import FastText

model = FastText(sentences, vector_size=50, window=3, min_count=1, epochs=100)
# 即使没见过某个词，也能通过字符组合给出向量
```

### 5.3 从词向量到上下文向量
| 方法 | 特点 | 局限 |
|------|------|------|
| Word2Vec / GloVe | 每个词一个固定向量 | "bank"（银行/河岸）同一个向量 |
| ELMo | 上下文相关的词向量 | 基于LSTM，较慢 |
| BERT | 深度双向上下文向量 | Transformer架构，效果好 |
| GPT | 单向上下文向量 | 适合生成任务 |

---

## 六、文本分类实战示例

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split

# 模拟情感分析数据
texts = [
    "这个产品非常好用", "质量很差退货了", "超级喜欢推荐购买",
    "不好用很失望", "性价比很高", "再也不会买了",
    "物美价廉好评", "做工粗糙差评", "用了很满意", "垃圾产品别买"
]
labels = [1, 0, 1, 0, 1, 0, 1, 0, 1, 0]  # 1=正面 0=负面

# TF-IDF 向量化
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(texts)

# 划分数据
X_train, X_test, y_train, y_test = train_test_split(X, labels, test_size=0.3, random_state=42)

# 朴素贝叶斯分类
model = MultinomialNB()
model.fit(X_train, y_train)
y_pred = model.predict(X_test)

print(classification_report(y_test, y_pred, target_names=['负面', '正面']))
```

---

## 速查表

| 概念 | 说明 |
|------|------|
| 分词 | 将文本切分为词/字 |
| 停用词 | 无实际意义的高频词（的、是、the） |
| 词干化 | 截断词尾（running→run） |
| 词袋模型 | 词频向量，忽略词序 |
| TF-IDF | 词频×逆文档频率，衡量词的重要性 |
| Word2Vec | 低维稠密词向量，捕获语义 |
| CBOW | 上下文预测中心词 |
| Skip-gram | 中心词预测上下文 |
| 余弦相似度 | 两个向量的夹角余弦，衡量相似性 |
