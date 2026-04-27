# 5.4 今日学习：Transformer架构、注意力机制

## 学习目标
1. 理解注意力机制的动机和原理
2. 掌握自注意力（Self-Attention）的计算
3. 掌握多头注意力（Multi-Head Attention）
4. 理解 Transformer 的完整架构
5. 理解位置编码的作用
6. 了解 Transformer 的关键组件

---

## 一、注意力机制的动机

### 1.1 Seq2Seq 的瓶颈
```
编码器把整个句子压缩成一个向量：
"我 今天 在 北京 的 清华 大学 学习 自然 语言 处理" → [一个向量]

问题：信息瓶颈，长句子信息丢失严重
```

### 1.2 注意力的思想
翻译 "processing" 时，不需要关注所有词，只需要关注 "处理"：
```
"我 今天 在 北京 的 清华 大学 学习 自然 语言 处理"
                                              ↑↑↑↑
                                          高注意力权重
翻译输出 → "processing"
```

注意力 = **加权求和**，让模型决定关注哪些部分。

---

## 二、注意力机制原理

### 2.1 Query-Key-Value 框架
```
Query（查询）：我在找什么？
Key（键）：    每个位置有什么？
Value（值）：  每个位置的实际内容

过程：
1. 用 Query 与每个 Key 计算相似度 → 注意力分数
2. Softmax 归一化 → 注意力权重（和为1）
3. 用权重对 Value 加权求和 → 输出
```

### 2.2 缩放点积注意力
```
Attention(Q, K, V) = softmax(Q × K^T / √d_k) × V

Q: 查询矩阵 (seq_len, d_k)
K: 键矩阵   (seq_len, d_k)
V: 值矩阵   (seq_len, d_v)
d_k: Key的维度（用于缩放，防止点积值过大）
```

### 2.3 计算示例
```
假设 3 个词，维度 d_k = 2

Q = [[1, 0],      K = [[1, 0],      V = [[1, 2],
     [0, 1],           [0, 1],           [3, 4],
     [1, 1]]           [1, 1]]           [5, 6]]

步骤1：Q × K^T
[[1,0],[0,1],[1,1]] × [[1,0,1],[0,1,1]]
= [[1, 0, 1],
   [0, 1, 1],
   [1, 1, 2]]

步骤2：除以 √d_k = √2 ≈ 1.41
= [[0.71, 0, 0.71],
   [0, 0.71, 0.71],
   [0.71, 0.71, 1.41]]

步骤3：Softmax（每行归一化）
≈ [[0.38, 0.24, 0.38],
   [0.24, 0.38, 0.38],
   [0.27, 0.27, 0.46]]

步骤4：乘以 V
输出 = 权重 × V → 加权求和结果
```

---

## 三、自注意力（Self-Attention）

### 3.1 概念
自注意力中，Q、K、V 都来自同一个输入序列。每个词都能关注序列中的所有其他词。

```
输入："The cat sat on the mat"

计算 "cat" 的表示时：
- "cat" 作为 Query
- 所有词作为 Key 和 Value
- "cat" 可能会高度关注 "sat"（主语和动词关系）
```

### 3.2 与 RNN 的对比

| 对比 | RNN | Self-Attention |
|------|-----|----------------|
| 距离依赖 | 需要逐步传递，长距离困难 | 直接计算，任意距离O(1) |
| 并行性 | 时间步必须顺序执行 | 所有位置可以并行计算 |
| 计算复杂度 | O(n) | O(n²)（n为序列长度） |

### 3.3 PyTorch 实现
```python
import torch
import torch.nn as nn
import torch.nn.functional as F
import math

def scaled_dot_product_attention(Q, K, V, mask=None):
    """缩放点积注意力"""
    d_k = Q.size(-1)
    scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(d_k)

    if mask is not None:
        scores = scores.masked_fill(mask == 0, float('-inf'))

    attention_weights = F.softmax(scores, dim=-1)
    output = torch.matmul(attention_weights, V)
    return output, attention_weights

# 示例
seq_len, d_model = 5, 64
Q = torch.randn(1, seq_len, d_model)
K = torch.randn(1, seq_len, d_model)
V = torch.randn(1, seq_len, d_model)

output, weights = scaled_dot_product_attention(Q, K, V)
print(f"输出: {output.shape}")     # (1, 5, 64)
print(f"注意力权重: {weights.shape}")  # (1, 5, 5)
```

---

## 四、多头注意力（Multi-Head Attention）

### 4.1 为什么需要多头
单个注意力只能学习一种关系模式。多头注意力让模型同时关注不同类型的信息：
- 头1：关注语法关系（主谓）
- 头2：关注语义关系（同义词）
- 头3：关注位置关系（相邻词）

### 4.2 计算过程
```
MultiHead(Q, K, V):
  1. 将 Q, K, V 分别线性变换为 h 组
  2. 每组独立做注意力计算
  3. 拼接所有头的输出
  4. 再做一次线性变换

d_model = 512, num_heads = 8
→ 每个头的维度 = 512 / 8 = 64
```

### 4.3 PyTorch 实现
```python
class MultiHeadAttention(nn.Module):
    def __init__(self, d_model, num_heads):
        super().__init__()
        self.num_heads = num_heads
        self.d_k = d_model // num_heads

        self.W_q = nn.Linear(d_model, d_model)
        self.W_k = nn.Linear(d_model, d_model)
        self.W_v = nn.Linear(d_model, d_model)
        self.W_o = nn.Linear(d_model, d_model)

    def forward(self, Q, K, V, mask=None):
        batch_size = Q.size(0)

        # 线性变换并分头
        Q = self.W_q(Q).view(batch_size, -1, self.num_heads, self.d_k).transpose(1, 2)
        K = self.W_k(K).view(batch_size, -1, self.num_heads, self.d_k).transpose(1, 2)
        V = self.W_v(V).view(batch_size, -1, self.num_heads, self.d_k).transpose(1, 2)
        # 形状: (batch, num_heads, seq_len, d_k)

        # 注意力计算
        output, weights = scaled_dot_product_attention(Q, K, V, mask)

        # 合并多头
        output = output.transpose(1, 2).contiguous().view(batch_size, -1, self.num_heads * self.d_k)
        return self.W_o(output)

# 使用
mha = MultiHeadAttention(d_model=512, num_heads=8)
x = torch.randn(2, 10, 512)  # (batch=2, seq_len=10, d_model=512)
out = mha(x, x, x)
print(f"输出: {out.shape}")  # (2, 10, 512)
```

---

## 五、Transformer 完整架构

### 5.1 整体结构
```
输入 → [Embedding + 位置编码]
          ↓
    ┌─────────────────┐
    │   Encoder ×N     │    N=6 层
    │  ┌─────────────┐ │
    │  │ Multi-Head   │ │
    │  │ Attention    │ │
    │  ├─────────────┤ │
    │  │ Add & Norm   │ │    残差连接 + 层归一化
    │  ├─────────────┤ │
    │  │ Feed Forward │ │    全连接层
    │  ├─────────────┤ │
    │  │ Add & Norm   │ │
    │  └─────────────┘ │
    └─────────────────┘
          ↓
    ┌─────────────────┐
    │   Decoder ×N     │
    │  ┌─────────────┐ │
    │  │ Masked       │ │    遮蔽注意力（不能看未来）
    │  │ Multi-Head   │ │
    │  ├─────────────┤ │
    │  │ Add & Norm   │ │
    │  ├─────────────┤ │
    │  │ Cross        │ │    交叉注意力（关注编码器输出）
    │  │ Attention    │ │
    │  ├─────────────┤ │
    │  │ Add & Norm   │ │
    │  ├─────────────┤ │
    │  │ Feed Forward │ │
    │  ├─────────────┤ │
    │  │ Add & Norm   │ │
    │  └─────────────┘ │
    └─────────────────┘
          ↓
    [Linear + Softmax] → 输出
```

### 5.2 关键组件

#### 残差连接（Residual Connection）
```python
# output = LayerNorm(x + SubLayer(x))
# 让梯度直接流过，缓解梯度消失
```

#### 层归一化（Layer Normalization）
```python
# 对每个样本的特征维度做归一化
# 稳定训练，加速收敛
```

#### 前馈网络（Feed Forward）
```python
# FFN(x) = ReLU(x × W₁ + b₁) × W₂ + b₂
# 两层全连接，中间维度通常是 d_model 的4倍
# d_model=512 → 中间维度=2048
```

---

## 六、位置编码（Positional Encoding）

### 6.1 为什么需要位置编码
Self-Attention 是**无序**的（对输入做置换不影响输出），需要额外加入位置信息。

### 6.2 正弦位置编码
```
PE(pos, 2i)   = sin(pos / 10000^(2i/d_model))
PE(pos, 2i+1) = cos(pos / 10000^(2i/d_model))

pos = 词的位置（0, 1, 2, ...）
i   = 维度索引
```

### 6.3 实现
```python
class PositionalEncoding(nn.Module):
    def __init__(self, d_model, max_len=5000):
        super().__init__()
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len).unsqueeze(1).float()
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * -(math.log(10000.0) / d_model))

        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        pe = pe.unsqueeze(0)  # (1, max_len, d_model)
        self.register_buffer('pe', pe)

    def forward(self, x):
        return x + self.pe[:, :x.size(1)]
```

---

## 七、Mask 机制

### 7.1 Padding Mask
处理不等长序列时，短句子用 padding 补齐，注意力计算时需要忽略 padding 位置。

### 7.2 Causal Mask（因果遮蔽）
解码器中，位置 i 只能关注 ≤i 的位置（不能看未来）。

```
              位置1  位置2  位置3  位置4
查询位置1  [  ✓      ✗      ✗      ✗  ]
查询位置2  [  ✓      ✓      ✗      ✗  ]
查询位置3  [  ✓      ✓      ✓      ✗  ]
查询位置4  [  ✓      ✓      ✓      ✓  ]
```

```python
def causal_mask(size):
    mask = torch.triu(torch.ones(size, size), diagonal=1)
    return mask == 0  # True的位置可以关注
```

---

## 八、Transformer 的优势

| 对比 | RNN | Transformer |
|------|-----|-------------|
| 并行计算 | 不能（顺序处理） | 可以（所有位置同时计算） |
| 长距离依赖 | 困难（梯度消失） | 容易（直接注意力） |
| 训练速度 | 慢 | 快（GPU友好） |
| 可解释性 | 差 | 好（注意力权重可视化） |

### Transformer 的影响
```
Transformer (2017)
├── Encoder-only：BERT（理解任务）
├── Decoder-only：GPT（生成任务）← 当前主流
└── Encoder-Decoder：T5, BART（翻译、摘要）
```

---

## 速查表

| 概念 | 说明 |
|------|------|
| 注意力 | 加权求和，关注重要部分 |
| Q/K/V | 查询/键/值，注意力的三要素 |
| 自注意力 | Q、K、V来自同一序列 |
| 多头注意力 | 多组注意力并行，捕获不同关系 |
| 位置编码 | 给模型提供词的位置信息 |
| 残差连接 | y = x + f(x)，缓解梯度消失 |
| 层归一化 | 稳定训练 |
| Causal Mask | 防止看到未来信息 |
| Encoder | 双向注意力，理解输入 |
| Decoder | 因果注意力，生成输出 |
