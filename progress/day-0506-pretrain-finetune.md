# 5.6 今日学习：大模型预训练&微调基础认知

## 学习目标
1. 理解预训练的流程与目标
2. 掌握微调的概念与方法
3. 理解 SFT、RLHF 的流程
4. 掌握参数高效微调方法（LoRA）
5. 了解 Prompt Engineering 基础
6. 理解大模型训练的完整流程

---

## 一、大模型训练的三个阶段

```
阶段1：预训练（Pre-training）
  大量无标注文本 → 学习语言知识
  耗时最长，成本最高
      ↓
阶段2：有监督微调（SFT）
  指令-回答数据 → 学习遵循指令
  让模型变得"有用"
      ↓
阶段3：对齐（RLHF/DPO）
  人类偏好数据 → 学习人类价值观
  让模型变得"安全、有帮助"
```

---

## 二、预训练（Pre-training）

### 2.1 目标
在海量文本上学习语言的基本规律，获得通用的语言表示能力。

### 2.2 训练方式
```
自回归语言模型（GPT类）：
  输入："今天天气真"
  目标：预测下一个词 "好"

  具体过程：
  输入：[今天] [天气] [真]  [好]
  标签：[天气] [真]  [好] [。]
  ↑ 每个位置预测下一个词
```

### 2.3 训练数据
```
数据来源：
- 网页（Common Crawl）
- 书籍（Books）
- 维基百科
- 代码（GitHub）
- 论文（ArXiv）
- 社交媒体

数据处理：
1. 去重（精确去重 + 模糊去重）
2. 质量过滤（去低质量内容）
3. 敏感内容过滤
4. 语言识别和分类
5. Tokenization（分词编码）

典型规模：
- Llama 3: 15万亿+ Tokens
- GPT-3: 3000亿 Tokens
```

### 2.4 Tokenizer
将文本转换为模型可处理的数字序列。

```python
# BPE (Byte-Pair Encoding) 是最常用的分词算法
# 示例：
"unhappiness" → ["un", "happi", "ness"] → [156, 8432, 1287]
"你好世界" → ["你好", "世界"] → [35281, 40526]
```

```python
from transformers import AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("meta-llama/Llama-2-7b")

text = "Hello, how are you?"
tokens = tokenizer.encode(text)
print(f"Token IDs: {tokens}")
print(f"Tokens: {tokenizer.tokenize(text)}")
decoded = tokenizer.decode(tokens)
print(f"解码: {decoded}")
```

### 2.5 预训练的计算资源
```
Llama 2-70B 训练消耗：
- 1,720,320 GPU 小时（A100-80GB）
- 约 2000 个 GPU 训练数月
- 电费估计数百万美元

普通人无法从零预训练大模型，但可以：
- 使用开源预训练模型
- 在其基础上微调
```

---

## 三、有监督微调（SFT）

### 3.1 为什么需要 SFT
预训练后的模型只会"续写"文本，不会按指令回答问题：

```
预训练模型：
  输入："中国的首都是"
  输出："中国的首都是北京，北京是一个历史悠久的城市，位于华北平原..."
        （续写，停不下来）

SFT 后的模型：
  输入："中国的首都是哪里？"
  输出："中国的首都是北京。"
        （简洁回答问题）
```

### 3.2 SFT 数据格式
```json
{
  "instruction": "请用一句话总结以下文本",
  "input": "机器学习是人工智能的一个分支...",
  "output": "机器学习是AI的分支，让计算机从数据中自动学习。"
}
```

常见数据集：
- Alpaca（52K 指令数据）
- ShareGPT（用户对话数据）
- FLAN（多任务指令数据）

### 3.3 SFT 训练
```python
# 伪代码
for batch in dataloader:
    input_ids = batch["input_ids"]      # 指令 + 输入
    labels = batch["labels"]            # 期望输出

    outputs = model(input_ids)
    loss = cross_entropy(outputs, labels)

    loss.backward()
    optimizer.step()
```

---

## 四、RLHF（基于人类反馈的强化学习）

### 4.1 为什么需要 RLHF
SFT 后模型能回答问题了，但可能：
- 编造事实（幻觉）
- 输出有害内容
- 回答不够有帮助

### 4.2 RLHF 三步流程

```
步骤1：收集人类偏好数据
  问题："如何做番茄炒蛋？"
  回答A："1. 打鸡蛋 2. 切番茄 3. 先炒蛋 4. 再炒番茄 5. 混合调味"
  回答B："把番茄和鸡蛋放在一起炒就行了"
  人类标注：A > B（A更好）

步骤2：训练奖励模型（Reward Model）
  学习人类的偏好
  给回答打分：A=0.8, B=0.3

步骤3：用 PPO 优化语言模型
  生成回答 → 奖励模型打分 → 调整模型使高分回答概率增大
```

### 4.3 DPO（直接偏好优化）
RLHF 的简化版，不需要单独训练奖励模型：

```
DPO 直接用偏好数据优化模型：
  增大"好回答"的概率
  减小"差回答"的概率

优点：更简单、更稳定
目前很多模型采用 DPO 替代 RLHF
```

---

## 五、参数高效微调（PEFT）

### 5.1 为什么需要 PEFT
全量微调需要更新所有参数，内存和计算开销大：
```
Llama 2-7B 全量微调：
- 参数：7B × 4字节 = 28GB
- 梯度：28GB
- 优化器状态：56GB
- 总计：~112GB 显存
```

### 5.2 LoRA（低秩适配）

核心思想：冻结原始参数，只训练两个小矩阵。

```
原始：Y = W × X          W: (d, d) 大矩阵

LoRA：Y = W × X + (A × B) × X
      W: 冻结不动
      A: (d, r) 小矩阵     r << d（如 r=8）
      B: (r, d) 小矩阵
      只训练 A 和 B

参数量对比：
  原始 W: d×d = 4096×4096 = 16M
  LoRA A+B: d×r + r×d = 4096×8 + 8×4096 = 65K
  减少 99.6% 的可训练参数！
```

### 5.3 LoRA 实现
```python
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM

# 加载基础模型
model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-2-7b")

# 配置 LoRA
lora_config = LoraConfig(
    r=8,                     # 秩
    lora_alpha=16,           # 缩放系数
    target_modules=["q_proj", "v_proj"],  # 对哪些层应用
    lora_dropout=0.1,
    bias="none"
)

# 应用 LoRA
model = get_peft_model(model, lora_config)
model.print_trainable_parameters()
# trainable params: 4,194,304 (0.06%)
# all params: 6,742,609,920
```

### 5.4 QLoRA
LoRA + 量化：将模型权重压缩到 4-bit，进一步降低显存：

```
QLoRA 显存需求：
  Llama 2-7B: ~6GB（可在消费级GPU上微调！）
  Llama 2-13B: ~12GB
```

### 5.5 其他 PEFT 方法

| 方法 | 原理 | 特点 |
|------|------|------|
| LoRA | 低秩矩阵分解 | 最常用，效果好 |
| Prefix Tuning | 在每层前加可学习前缀 | 不修改原模型 |
| Adapter | 在层间插入小网络 | 较早的方法 |
| Prompt Tuning | 学习连续提示向量 | 最轻量 |

---

## 六、Prompt Engineering

### 6.1 什么是 Prompt
给模型的输入提示，引导模型生成期望的输出。

### 6.2 常用技巧

#### 角色设定
```
你是一个经验丰富的Python工程师。请帮我解释以下代码的作用：
```

#### Few-shot 示例
```
将英文翻译为中文：
English: Hello → Chinese: 你好
English: Thank you → Chinese: 谢谢
English: Good morning → Chinese:
```

#### 思维链（Chain-of-Thought）
```
问题：小明有5个苹果，给了小红2个，又买了3个，现在有几个？

普通回答：6个

CoT回答：
让我一步步思考：
1. 小明开始有 5 个苹果
2. 给了小红 2 个：5 - 2 = 3 个
3. 又买了 3 个：3 + 3 = 6 个
所以小明现在有 6 个苹果。
```

#### 结构化输出
```
请分析以下文本的情感，以JSON格式输出：
{
  "text": "这个产品太棒了",
  "sentiment": "positive/negative/neutral",
  "confidence": 0.0-1.0
}
```

---

## 七、大模型训练完整流程总结

```
第1阶段：预训练
├── 数据：万亿级 Token，网页/书籍/代码
├── 目标：预测下一个 Token
├── 结果：Base Model（只会续写）
├── 成本：数百万美元，数千GPU
└── 代表：Llama-3-Base

第2阶段：有监督微调（SFT）
├── 数据：数万~数十万条指令数据
├── 目标：学习遵循指令
├── 方法：全量微调 或 LoRA
├── 结果：能回答问题的模型
└── 成本：数千~数万美元

第3阶段：对齐（RLHF/DPO）
├── 数据：人类偏好数据（A比B好）
├── 目标：对齐人类价值观
├── 方法：PPO / DPO
├── 结果：安全、有帮助的模型
└── 代表：Llama-3-Instruct, ChatGPT

第4阶段（可选）：持续微调
├── 领域数据微调（医疗、法律）
├── RAG（检索增强生成）
└── Agent（工具调用）
```

---

## 八、实践路径

### 8.1 个人可以做什么
```
1. 使用预训练模型（推理）
   - Hugging Face Transformers
   - 调用API（OpenAI, Claude）

2. 微调模型
   - LoRA/QLoRA 微调 7B~13B 模型
   - 单张 24GB GPU 即可

3. Prompt Engineering
   - 零成本，即可使用
   - 通过好的提示词获得更好结果
```

### 8.2 推荐工具

| 工具 | 用途 |
|------|------|
| Hugging Face | 模型下载、推理、训练 |
| PEFT | 参数高效微调 |
| TRL | RLHF/DPO 训练 |
| vLLM | 高效推理服务 |
| Ollama | 本地运行大模型 |
| LangChain | 大模型应用开发 |

---

## 速查表

| 概念 | 说明 |
|------|------|
| 预训练 | 海量文本学习语言知识，预测下一个词 |
| SFT | 有监督微调，学习遵循指令 |
| RLHF | 基于人类反馈优化，对齐价值观 |
| DPO | RLHF的简化版，直接用偏好数据训练 |
| LoRA | 冻结原参数，只训练低秩矩阵 |
| QLoRA | LoRA + 4bit量化，省显存 |
| Tokenizer | 文本→Token ID，BPE最常用 |
| Prompt | 给模型的输入提示 |
| CoT | 思维链，让模型逐步推理 |
| Few-shot | 在提示中给几个例子 |
| Base Model | 预训练后的模型，只会续写 |
| Instruct Model | SFT+对齐后的模型，会对话 |
