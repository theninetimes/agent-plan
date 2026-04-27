# 5.5 今日学习：GPT模型演进、Llama3基础架构

## 学习目标
1. 理解 GPT 系列模型的演进历程
2. 掌握 GPT 的核心原理（自回归生成）
3. 理解 BERT vs GPT 的区别
4. 掌握 Llama 系列的架构改进
5. 了解大模型的关键技术（RoPE、RMSNorm、GQA）
6. 了解模型规模与涌现能力

---

## 一、语言模型基础

### 1.1 什么是语言模型
语言模型的目标：给定前面的词，预测下一个词的概率。

```
P("学习" | "我", "喜欢", "机器") = ?

训练目标：最大化正确的下一个词的概率
```

### 1.2 自回归生成
```
输入：   "今天天气"
第1步：  "今天天气" → "真"
第2步：  "今天天气真" → "好"
第3步：  "今天天气真好" → <结束>

每次预测一个词，把预测结果加入输入，继续预测
```

---

## 二、BERT vs GPT

### 2.1 架构对比

| 对比 | BERT | GPT |
|------|------|-----|
| 架构 | Transformer Encoder | Transformer Decoder |
| 注意力 | 双向（能看前后文） | 单向（只能看前文） |
| 训练目标 | 完形填空（MLM） | 预测下一个词（CLM） |
| 适合任务 | 理解（分类、问答） | 生成（文本生成、对话） |

### 2.2 训练方式
```
BERT（双向）：
"我 [MASK] 机器 学习"  → 预测 [MASK] = "喜欢"
                         可以同时看左右两边

GPT（单向）：
"我"              → 预测 "喜欢"
"我 喜欢"         → 预测 "机器"
"我 喜欢 机器"    → 预测 "学习"
                    只能看左边
```

---

## 三、GPT 演进

### 3.1 GPT-1（2018）
- 12层 Transformer Decoder，1.17亿参数
- 首次证明"预训练+微调"范式有效
- 思路：大量无标注文本预训练 → 少量标注数据微调

### 3.2 GPT-2（2019）
- 48层，15亿参数
- 关键发现：**零样本学习（Zero-shot）**
- 不需要微调，直接用提示词（prompt）完成任务
- "翻译成法语：Hello → " 模型就能翻译

### 3.3 GPT-3（2020）
- 96层，1750亿参数
- **少样本学习（Few-shot）**：在提示中给几个例子就能完成新任务
- In-Context Learning（上下文学习）的发现
- 规模的暴力美学：参数量增大，能力涌现

```
Zero-shot：直接问
  "把下面的英文翻译成中文：Hello world"

Few-shot：给几个例子
  "英文→中文：
   Hello → 你好
   Thank you → 谢谢
   Good morning → "
```

### 3.4 GPT-4（2023）
- 多模态（文本+图像）
- 更强的推理能力
- 更长的上下文窗口
- 具体参数未公开

### 3.5 规模定律（Scaling Laws）
```
模型性能 ∝ f(参数量, 数据量, 计算量)

三者需要同步增长，才能持续提升性能
```

---

## 四、Llama 系列

### 4.1 Llama 1（2023.2，Meta）
- 开源大模型的里程碑
- 7B / 13B / 33B / 65B 四个版本
- 关键发现：小模型 + 更多数据 > 大模型 + 少数据
- Llama-13B 在部分任务上超过 GPT-3（175B）

### 4.2 Llama 2（2023.7）
- 7B / 13B / 70B
- 训练数据增加 40%（2万亿 Token）
- 上下文长度从 2048 → 4096
- 推出 Llama 2-Chat（对话优化版）

### 4.3 Llama 3（2024.4）
- 8B / 70B / 405B
- 训练数据：15万亿+ Token
- 上下文长度：8192（后续扩展到128K）
- 词表大小：32K → 128K（支持更多语言）
- 405B 版本接近 GPT-4 水平

---

## 五、Llama 架构详解

Llama 基于 GPT 架构（Decoder-only Transformer），但做了多项改进：

### 5.1 整体结构
```
输入 Token IDs
      ↓
[Token Embedding]
      ↓
┌────────────────────┐
│  Transformer Block  │ × N 层
│  ┌───────────────┐  │
│  │  RMSNorm       │  │  ← Pre-Norm（归一化在前）
│  │  ↓             │  │
│  │  GQA Attention │  │  ← 分组查询注意力
│  │  + RoPE        │  │  ← 旋转位置编码
│  │  + Residual    │  │
│  ├───────────────┤  │
│  │  RMSNorm       │  │
│  │  ↓             │  │
│  │  SwiGLU FFN    │  │  ← SwiGLU激活函数
│  │  + Residual    │  │
│  └───────────────┘  │
└────────────────────┘
      ↓
[RMSNorm]
      ↓
[Linear → Vocab Size]
      ↓
输出下一个 Token 的概率
```

### 5.2 RMSNorm（均方根归一化）
替代 LayerNorm，去掉了均值中心化，只做缩放：

```python
class RMSNorm(nn.Module):
    def __init__(self, dim, eps=1e-6):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def forward(self, x):
        rms = torch.sqrt(torch.mean(x ** 2, dim=-1, keepdim=True) + self.eps)
        return x / rms * self.weight
```

优点：计算更简单，效果相当。

### 5.3 RoPE（旋转位置编码）
替代正弦位置编码，将位置信息融入注意力的 Q 和 K 中：

```
核心思想：
- 不是加法（原始Transformer：embedding + PE）
- 而是旋转（对Q和K做旋转变换）
- 两个位置的注意力分数只取决于它们的相对距离

优点：
- 天然支持相对位置
- 外推性好（训练短序列，推理长序列）
```

### 5.4 GQA（分组查询注意力）
```
MHA（多头注意力）：每个头都有独立的 Q、K、V
  Q: 32头  K: 32头  V: 32头   ← 参数多

MQA（多查询注意力）：K和V共享1个头
  Q: 32头  K: 1头   V: 1头    ← 太少，质量下降

GQA（分组查询注意力）：K和V分组共享
  Q: 32头  K: 8组   V: 8组    ← 折中，Llama 2/3 使用

效果：推理速度更快，效果接近MHA
```

### 5.5 SwiGLU 激活函数
替代 ReLU/GELU：

```python
# 原始 FFN：
# FFN(x) = ReLU(xW₁)W₂

# SwiGLU FFN：
# FFN(x) = (Swish(xW₁) ⊙ xW₃)W₂
# Swish(x) = x × sigmoid(x)
# ⊙ 表示逐元素相乘

class SwiGLU(nn.Module):
    def __init__(self, d_model, d_ff):
        super().__init__()
        self.w1 = nn.Linear(d_model, d_ff, bias=False)
        self.w2 = nn.Linear(d_ff, d_model, bias=False)
        self.w3 = nn.Linear(d_model, d_ff, bias=False)

    def forward(self, x):
        return self.w2(F.silu(self.w1(x)) * self.w3(x))
```

---

## 六、Llama 各版本参数对比

| 参数 | Llama 1-7B | Llama 2-7B | Llama 3-8B |
|------|-----------|-----------|-----------|
| 层数 | 32 | 32 | 32 |
| 隐藏维度 | 4096 | 4096 | 4096 |
| 注意力头数 | 32 | 32 | 32 |
| KV头数 | 32（MHA） | 32（MHA） | 8（GQA） |
| 词表大小 | 32000 | 32000 | 128256 |
| 上下文长度 | 2048 | 4096 | 8192 |
| 训练数据 | 1.4T tokens | 2T tokens | 15T+ tokens |
| 位置编码 | RoPE | RoPE | RoPE |
| 归一化 | RMSNorm | RMSNorm | RMSNorm |
| 激活函数 | SwiGLU | SwiGLU | SwiGLU |

---

## 七、涌现能力（Emergent Abilities）

### 7.1 什么是涌现
当模型规模超过某个阈值时，突然出现的新能力：

```
模型规模:   小 ────────────────────→ 大
能力:       │                    ╱
            │                   ╱
            │                  ╱  突然出现！
            │─────────────────╱
```

### 7.2 涌现能力示例
- **思维链推理（Chain-of-Thought）**：一步步推理
- **代码生成**：理解需求并写代码
- **多语言翻译**：未专门训练但能翻译
- **数学推理**：解数学题

---

## 八、生成策略

### 8.1 贪心搜索（Greedy）
每步选概率最高的词。简单但可能不是全局最优。

### 8.2 温度采样（Temperature）
```python
# temperature > 1：更随机（创造性）
# temperature < 1：更确定（保守）
# temperature = 0：等于贪心搜索

probs = softmax(logits / temperature)
```

### 8.3 Top-k 采样
只从概率最高的 k 个词中采样。

### 8.4 Top-p（Nucleus）采样
从累积概率达到 p 的最小词集中采样。

```python
# top_p = 0.9：从累积概率 90% 的词中采样
# 自适应调节候选词数量
```

---

## 速查表

| 概念 | 说明 |
|------|------|
| GPT | Decoder-only，自回归，预测下一个词 |
| BERT | Encoder-only，双向，完形填空 |
| Llama | Meta开源，基于GPT架构的改进 |
| RMSNorm | 简化的归一化，替代LayerNorm |
| RoPE | 旋转位置编码，支持相对位置 |
| GQA | 分组查询注意力，加速推理 |
| SwiGLU | 门控激活函数，替代ReLU |
| Scaling Laws | 性能随参数/数据/计算增长 |
| 涌现能力 | 规模到一定程度突然出现的新能力 |
| Temperature | 控制生成随机性 |
