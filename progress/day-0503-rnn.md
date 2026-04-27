# 5.3 今日学习：RNN模型原理、序列模型入门

## 学习目标
1. 理解序列数据的特点
2. 掌握 RNN 的基本结构和原理
3. 理解梯度消失/爆炸问题
4. 掌握 LSTM 和 GRU 的原理
5. 了解 Seq2Seq 架构
6. 能用 PyTorch 实现简单的 RNN

---

## 一、序列数据

### 1.1 什么是序列数据
数据中元素的**顺序**很重要，当前数据依赖于之前的数据。

| 类型 | 示例 |
|------|------|
| 文本 | "我/喜欢/机器/学习" |
| 时间序列 | 股票价格、天气温度 |
| 语音 | 音频波形 |
| 视频 | 连续图像帧 |
| DNA | ATCGGATC... |

### 1.2 为什么需要序列模型
- 前馈神经网络（全连接）：输入固定长度，无法处理变长序列
- 词袋模型：忽略了词序
- "猫追狗" 和 "狗追猫" 意思完全不同，需要考虑顺序

---

## 二、RNN 基本原理

### 2.1 结构
```
    输出       输出       输出       输出
     ↑          ↑          ↑          ↑
  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐
  │  h₁  │→│  h₂  │→│  h₃  │→│  h₄  │
  └──────┘  └──────┘  └──────┘  └──────┘
     ↑          ↑          ↑          ↑
    "我"      "喜欢"     "机器"     "学习"
```

每个时间步：
```
h_t = tanh(W_hh × h_(t-1) + W_xh × x_t + b_h)
y_t = W_hy × h_t + b_y

h_t   = 当前隐状态（"记忆"）
h_(t-1) = 上一步的隐状态
x_t   = 当前输入
W     = 权重矩阵（所有时间步共享）
```

### 2.2 核心思想
- **隐状态 h** 是 RNN 的"记忆"，携带了之前所有输入的信息
- 每个时间步都用**相同的参数**处理，参数共享
- 可以处理**任意长度**的输入序列

### 2.3 RNN 的应用模式

```
一对一：图像分类                    输入定长，输出定长
一对多：图像生成描述                一个输入，序列输出
多对一：情感分析                    序列输入，一个输出
多对多（等长）：词性标注            每个输入对应一个输出
多对多（不等长）：机器翻译          输入输出长度不同
```

---

## 三、RNN 的问题

### 3.1 梯度消失
```
输入1 → h1 → h2 → h3 → ... → h100 → 输出

反向传播时，梯度需要经过很多步相乘：
∂L/∂h1 = ∂L/∂h100 × ∂h100/∂h99 × ... × ∂h2/∂h1

如果每步梯度 < 1，连乘后梯度→0（消失）
如果每步梯度 > 1，连乘后梯度→∞（爆炸）
```

### 3.2 后果
- **梯度消失**：无法学习长距离依赖（"我出生在法国...所以我说_____"）
- **梯度爆炸**：训练不稳定，Loss 突然变成 NaN

### 3.3 解决方案
- 梯度爆炸：**梯度裁剪**（Gradient Clipping）
- 梯度消失：**LSTM** 或 **GRU**

---

## 四、LSTM（长短期记忆网络）

### 4.1 核心思想
LSTM 通过**门控机制**选择性地记住或遗忘信息。

### 4.2 三个门
```
┌─────────────────────────────────────────────┐
│                 LSTM Cell                     │
│                                               │
│  遗忘门(f)    输入门(i)    输出门(o)          │
│  "忘记什么"   "记住什么"   "输出什么"          │
│                                               │
│  C_(t-1) ──→ [×f] ──→ [+i×g] ──→ C_t        │
│              遗忘旧信息   加入新信息   细胞状态  │
│                                               │
│  h_t = o × tanh(C_t)                         │
│                                               │
└─────────────────────────────────────────────┘
```

### 4.3 公式
```
遗忘门：f_t = σ(W_f × [h_(t-1), x_t] + b_f)      决定丢弃多少旧信息
输入门：i_t = σ(W_i × [h_(t-1), x_t] + b_i)      决定接受多少新信息
候选值：g_t = tanh(W_g × [h_(t-1), x_t] + b_g)   生成新的候选信息
细胞状态：C_t = f_t × C_(t-1) + i_t × g_t         更新记忆
输出门：o_t = σ(W_o × [h_(t-1), x_t] + b_o)      决定输出多少
隐状态：h_t = o_t × tanh(C_t)                      最终输出

σ = Sigmoid函数（输出0~1，当作"开关"）
```

### 4.4 为什么 LSTM 能解决梯度消失
- 细胞状态 C 像一条"高速公路"，信息可以直通
- 遗忘门允许梯度直接流过（乘以接近1的值）
- 不需要经过多次非线性变换

---

## 五、GRU（门控循环单元）

### 5.1 简化版 LSTM
GRU 只有两个门，参数更少，训练更快。

```
更新门：z_t = σ(W_z × [h_(t-1), x_t])     控制保留多少旧信息
重置门：r_t = σ(W_r × [h_(t-1), x_t])     控制忽略多少旧信息
候选隐状态：h̃_t = tanh(W × [r_t × h_(t-1), x_t])
隐状态：h_t = (1-z_t) × h_(t-1) + z_t × h̃_t
```

### 5.2 LSTM vs GRU

| 对比 | LSTM | GRU |
|------|------|-----|
| 门的数量 | 3个（遗忘、输入、输出） | 2个（更新、重置） |
| 状态 | 细胞状态 C + 隐状态 h | 只有隐状态 h |
| 参数量 | 更多 | 更少 |
| 效果 | 长序列通常更好 | 短序列效果接近 |
| 训练速度 | 较慢 | 较快 |

---

## 六、PyTorch 实现

### 6.1 基本 RNN
```python
import torch
import torch.nn as nn

# 定义 RNN
rnn = nn.RNN(
    input_size=10,    # 输入特征维度
    hidden_size=20,   # 隐状态维度
    num_layers=1,     # RNN层数
    batch_first=True  # 输入格式 (batch, seq_len, features)
)

# 输入：(batch_size=3, seq_len=5, input_size=10)
x = torch.randn(3, 5, 10)
h0 = torch.zeros(1, 3, 20)  # 初始隐状态

output, h_n = rnn(x, h0)
print(f"输出形状: {output.shape}")  # (3, 5, 20) 每个时间步的隐状态
print(f"最终隐状态: {h_n.shape}")   # (1, 3, 20) 最后一个时间步
```

### 6.2 LSTM
```python
lstm = nn.LSTM(
    input_size=10,
    hidden_size=20,
    num_layers=2,       # 2层LSTM
    batch_first=True,
    dropout=0.1,        # 层间Dropout
    bidirectional=False # 单向
)

x = torch.randn(3, 5, 10)
h0 = torch.zeros(2, 3, 20)  # (num_layers, batch, hidden)
c0 = torch.zeros(2, 3, 20)  # LSTM额外的细胞状态

output, (h_n, c_n) = lstm(x, (h0, c0))
print(f"输出: {output.shape}")      # (3, 5, 20)
print(f"隐状态: {h_n.shape}")       # (2, 3, 20)
print(f"细胞状态: {c_n.shape}")     # (2, 3, 20)
```

### 6.3 GRU
```python
gru = nn.GRU(input_size=10, hidden_size=20, num_layers=1, batch_first=True)
x = torch.randn(3, 5, 10)
output, h_n = gru(x)  # GRU 不需要细胞状态
```

### 6.4 文本分类示例
```python
import torch
import torch.nn as nn

class TextClassifier(nn.Module):
    def __init__(self, vocab_size, embed_dim, hidden_dim, num_classes):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim)
        self.lstm = nn.LSTM(embed_dim, hidden_dim, batch_first=True)
        self.fc = nn.Linear(hidden_dim, num_classes)

    def forward(self, x):
        # x: (batch, seq_len) 词的索引
        embedded = self.embedding(x)        # (batch, seq_len, embed_dim)
        output, (h_n, c_n) = self.lstm(embedded)  # h_n: (1, batch, hidden)
        h_n = h_n.squeeze(0)                # (batch, hidden)
        logits = self.fc(h_n)               # (batch, num_classes)
        return logits

# 使用
model = TextClassifier(vocab_size=5000, embed_dim=100, hidden_dim=128, num_classes=2)
x = torch.randint(0, 5000, (32, 50))  # 32个句子，每句50个词
output = model(x)
print(f"输出: {output.shape}")  # (32, 2)
```

---

## 七、双向 RNN 与多层 RNN

### 7.1 双向 RNN（Bidirectional）
```
正向：我 → 喜欢 → 机器 → 学习
反向：学习 → 机器 → 喜欢 → 我

两个方向的隐状态拼接，获取更完整的上下文信息
```

```python
bilstm = nn.LSTM(10, 20, batch_first=True, bidirectional=True)
x = torch.randn(3, 5, 10)
output, (h_n, c_n) = bilstm(x)
print(f"输出: {output.shape}")  # (3, 5, 40) hidden_size×2
```

### 7.2 多层 RNN
```
        层3：h₁³ → h₂³ → h₃³ → h₄³ → 输出
              ↑      ↑      ↑      ↑
        层2：h₁² → h₂² → h₃² → h₄²
              ↑      ↑      ↑      ↑
        层1：h₁¹ → h₂¹ → h₃¹ → h₄¹
              ↑      ↑      ↑      ↑
             x₁     x₂     x₃     x₄
```

---

## 八、Seq2Seq（编码器-解码器）

### 8.1 架构
```
编码器（Encoder）              解码器（Decoder）
输入序列 → [LSTM] → 上下文向量 → [LSTM] → 输出序列

例：机器翻译
"我 喜欢 猫" → Encoder → context → Decoder → "I love cats"
```

### 8.2 局限性
- 所有输入信息压缩到一个固定长度的向量中
- 长序列信息会丢失
- **解决方案：注意力机制**（明天学习）

---

## 速查表

| 概念 | 说明 |
|------|------|
| RNN | 处理序列数据，隐状态传递信息 |
| 梯度消失 | 长序列训练困难，无法学习远距离依赖 |
| LSTM | 三个门（遗忘/输入/输出）+ 细胞状态 |
| GRU | 两个门（更新/重置），LSTM的简化版 |
| 双向RNN | 正向+反向，获取完整上下文 |
| Seq2Seq | 编码器-解码器架构，用于翻译等 |
| `nn.RNN` | PyTorch 基本RNN |
| `nn.LSTM` | PyTorch LSTM |
| `nn.GRU` | PyTorch GRU |
