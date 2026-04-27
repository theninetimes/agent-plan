"""5.6 大模型预训练&微调基础认知 练习题"""
import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np


def exercise1():
    """练习1：Tokenizer 模拟"""
    print("--- 练习1：简易Tokenizer ---\n")

    class SimpleTokenizer:
        def __init__(self):
            self.vocab = {}
            self.id_to_token = {}
            self.next_id = 0
            self._add_special("[PAD]")
            self._add_special("[UNK]")
            self._add_special("[BOS]")
            self._add_special("[EOS]")

        def _add_special(self, token):
            self.vocab[token] = self.next_id
            self.id_to_token[self.next_id] = token
            self.next_id += 1

        def build_vocab(self, texts):
            for text in texts:
                for char in text:
                    if char not in self.vocab:
                        self.vocab[char] = self.next_id
                        self.id_to_token[self.next_id] = char
                        self.next_id += 1

        def encode(self, text, max_len=None):
            ids = [self.vocab.get("[BOS]")]
            for char in text:
                ids.append(self.vocab.get(char, self.vocab["[UNK]"]))
            ids.append(self.vocab.get("[EOS]"))
            if max_len:
                ids = ids[:max_len]
                ids += [self.vocab["[PAD]"]] * (max_len - len(ids))
            return ids

        def decode(self, ids):
            tokens = []
            for i in ids:
                t = self.id_to_token.get(i, "[UNK]")
                if t in ("[PAD]", "[BOS]", "[EOS]"):
                    continue
                tokens.append(t)
            return "".join(tokens)

    texts = ["你好世界", "机器学习", "自然语言处理", "深度学习很有趣"]
    tokenizer = SimpleTokenizer()
    tokenizer.build_vocab(texts)

    print(f"  词表大小: {len(tokenizer.vocab)}")
    print(f"  特殊Token: [PAD]=0, [UNK]=1, [BOS]=2, [EOS]=3")

    for text in texts:
        ids = tokenizer.encode(text, max_len=10)
        decoded = tokenizer.decode(ids)
        print(f"  '{text}' → {ids} → '{decoded}'")


def exercise2():
    """练习2：模拟自回归预训练"""
    print("--- 练习2：自回归预训练模拟 ---\n")

    # 用字符级语言模型模拟预训练
    text = "机器学习是人工智能的核心技术之一"
    chars = list(set(text))
    char_to_id = {c: i for i, c in enumerate(chars)}
    id_to_char = {i: c for c, i in char_to_id.items()}
    vocab_size = len(chars)

    # 准备训练数据: 每个位置预测下一个字符
    data = [char_to_id[c] for c in text]
    X = torch.tensor(data[:-1]).unsqueeze(0)  # 输入
    y = torch.tensor(data[1:]).unsqueeze(0)   # 标签（下一个字符）

    print(f"  文本: {text}")
    print(f"  词表: {chars} ({vocab_size}个字符)")
    print(f"  训练样本:")
    for i in range(min(5, len(data) - 1)):
        print(f"    输入:'{text[i]}' → 预测:'{text[i+1]}'")

    # 简单模型
    model = nn.Sequential(
        nn.Embedding(vocab_size, 16),
        nn.LSTM(16, 32, batch_first=True),
    )
    fc = nn.Linear(32, vocab_size)
    optimizer = torch.optim.Adam(list(model.parameters()) + list(fc.parameters()), lr=0.01)

    for epoch in range(200):
        emb = model[0](X)
        out, _ = model[1](emb)
        logits = fc(out)
        loss = F.cross_entropy(logits.view(-1, vocab_size), y.view(-1))

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        if (epoch + 1) % 50 == 0:
            print(f"  Epoch {epoch+1}: loss={loss.item():.4f}")

    # 测试生成
    print(f"\n  生成测试:")
    with torch.no_grad():
        seed = "机器"
        generated = list(seed)
        input_ids = torch.tensor([[char_to_id[c] for c in seed]])

        for _ in range(8):
            emb = model[0](input_ids)
            out, _ = model[1](emb)
            logits = fc(out[:, -1, :])
            next_id = torch.argmax(logits, dim=-1).item()
            if next_id in id_to_char:
                generated.append(id_to_char[next_id])
                input_ids = torch.cat([input_ids, torch.tensor([[next_id]])], dim=1)

        print(f"  种子: '{seed}' → 生成: '{''.join(generated)}'")


def exercise3():
    """练习3：模拟LoRA微调"""
    print("--- 练习3：LoRA模拟 ---\n")

    class LoRALinear(nn.Module):
        def __init__(self, original_linear, r=4):
            super().__init__()
            in_features = original_linear.in_features
            out_features = original_linear.out_features

            # 冻结原始权重
            self.original = original_linear
            self.original.weight.requires_grad = False
            if self.original.bias is not None:
                self.original.bias.requires_grad = False

            # LoRA低秩矩阵
            self.lora_A = nn.Parameter(torch.randn(in_features, r) * 0.01)
            self.lora_B = nn.Parameter(torch.zeros(r, out_features))
            self.scaling = 1.0 / r

        def forward(self, x):
            original_out = self.original(x)
            lora_out = (x @ self.lora_A @ self.lora_B) * self.scaling
            return original_out + lora_out

    # 创建一个"大模型"的线性层
    d_model = 256
    original = nn.Linear(d_model, d_model)
    original_params = sum(p.numel() for p in original.parameters())

    # 应用 LoRA
    lora_layer = LoRALinear(original, r=8)

    trainable = sum(p.numel() for p in lora_layer.parameters() if p.requires_grad)
    total = sum(p.numel() for p in lora_layer.parameters())
    frozen = total - trainable

    print(f"  原始线性层: {d_model}×{d_model} = {original_params:,} 参数")
    print(f"  LoRA (r=8):")
    print(f"    冻结参数: {frozen:,}")
    print(f"    可训练参数: {trainable:,}")
    print(f"    可训练比例: {trainable/total:.2%}")
    print(f"    参数节省: {(1-trainable/original_params):.1%}")

    # 验证输出一致性
    x = torch.randn(2, 10, d_model)
    out = lora_layer(x)
    print(f"\n  输入: {tuple(x.shape)}")
    print(f"  输出: {tuple(out.shape)}")


def exercise4():
    """练习4：Prompt Engineering 实践"""
    print("--- 练习4：Prompt模板 ---\n")

    # 模拟不同 prompt 策略
    prompts = {
        "直接提问": "中国的首都是哪里？",

        "角色设定": "你是一个地理专家。请问中国的首都是哪里？",

        "Few-shot": """请回答以下地理问题：
问：日本的首都是哪里？答：东京
问：法国的首都是哪里？答：巴黎
问：中国的首都是哪里？答：""",

        "CoT": """请一步步思考：
问题：小明有5个苹果，给了小红2个，又买了3个，现在有几个？
思考过程：
1. 开始有5个
2. 给了2个：5-2=3个
3. 又买了3个：3+3=6个
答案：6个""",

        "结构化输出": """请分析以下文本的情感，以JSON格式输出：
文本：这个产品非常好用，推荐购买
输出格式：{"sentiment": "positive/negative", "confidence": 0.0-1.0}""",
    }

    for name, prompt in prompts.items():
        print(f"  [{name}]")
        lines = prompt.split('\n')
        for line in lines:
            print(f"    {line}")
        print()


def exercise5():
    """练习5：SFT数据准备"""
    print("--- 练习5：SFT训练数据格式 ---\n")

    # 模拟 SFT 数据集
    sft_data = [
        {
            "instruction": "请用一句话解释什么是机器学习",
            "input": "",
            "output": "机器学习是让计算机从数据中自动学习规律并做出预测的技术。"
        },
        {
            "instruction": "将以下文本翻译成英文",
            "input": "今天天气很好",
            "output": "The weather is nice today."
        },
        {
            "instruction": "对以下代码进行解释",
            "input": "print([x**2 for x in range(5)])",
            "output": "这行代码使用列表推导式，计算0到4每个数的平方，输出[0, 1, 4, 9, 16]。"
        },
        {
            "instruction": "判断以下评论的情感倾向",
            "input": "这家餐厅的菜品非常美味，服务也很周到",
            "output": "正面情感。评论者对餐厅的菜品和服务都给予了积极评价。"
        },
    ]

    # 转换为模型输入格式
    def format_prompt(item):
        if item["input"]:
            return f"### 指令：\n{item['instruction']}\n\n### 输入：\n{item['input']}\n\n### 回答：\n{item['output']}"
        else:
            return f"### 指令：\n{item['instruction']}\n\n### 回答：\n{item['output']}"

    print(f"  SFT数据集大小: {len(sft_data)}条")
    print()

    for i, item in enumerate(sft_data):
        formatted = format_prompt(item)
        print(f"  === 样本{i+1} ===")
        print(f"  {formatted}")
        print()

    # 统计
    total_chars = sum(len(format_prompt(d)) for d in sft_data)
    print(f"  数据统计:")
    print(f"    样本数: {len(sft_data)}")
    print(f"    平均长度: {total_chars // len(sft_data)} 字符")
    print(f"    有input的: {sum(1 for d in sft_data if d['input'])} 条")
    print(f"    无input的: {sum(1 for d in sft_data if not d['input'])} 条")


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
