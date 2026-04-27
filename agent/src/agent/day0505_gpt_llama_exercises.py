"""5.5 GPT模型演进、Llama3基础架构 练习题"""
import torch
import torch.nn as nn
import torch.nn.functional as F
import math


def exercise1():
    """练习1：实现RMSNorm"""
    print("--- 练习1：RMSNorm vs LayerNorm ---\n")

    class RMSNorm(nn.Module):
        def __init__(self, dim, eps=1e-6):
            super().__init__()
            self.eps = eps
            self.weight = nn.Parameter(torch.ones(dim))

        def forward(self, x):
            rms = torch.sqrt(torch.mean(x ** 2, dim=-1, keepdim=True) + self.eps)
            return x / rms * self.weight

    dim = 8
    rmsnorm = RMSNorm(dim)
    layernorm = nn.LayerNorm(dim)

    x = torch.randn(2, 4, dim)

    rms_out = rmsnorm(x)
    ln_out = layernorm(x)

    print(f"  输入形状: {tuple(x.shape)}")
    print(f"  输入样例: {x[0, 0].detach().numpy().round(3)}")
    print(f"  RMSNorm:  {rms_out[0, 0].detach().numpy().round(3)}")
    print(f"  LayerNorm:{ln_out[0, 0].detach().numpy().round(3)}")

    rms_params = sum(p.numel() for p in rmsnorm.parameters())
    ln_params = sum(p.numel() for p in layernorm.parameters())
    print(f"\n  RMSNorm 参数量: {rms_params} (只有缩放)")
    print(f"  LayerNorm 参数量: {ln_params} (缩放+偏移)")


def exercise2():
    """练习2：实现SwiGLU"""
    print("--- 练习2：SwiGLU激活函数 ---\n")

    class SwiGLU_FFN(nn.Module):
        def __init__(self, d_model, d_ff):
            super().__init__()
            self.w1 = nn.Linear(d_model, d_ff, bias=False)
            self.w2 = nn.Linear(d_ff, d_model, bias=False)
            self.w3 = nn.Linear(d_model, d_ff, bias=False)

        def forward(self, x):
            return self.w2(F.silu(self.w1(x)) * self.w3(x))

    class ReLU_FFN(nn.Module):
        def __init__(self, d_model, d_ff):
            super().__init__()
            self.w1 = nn.Linear(d_model, d_ff, bias=False)
            self.w2 = nn.Linear(d_ff, d_model, bias=False)

        def forward(self, x):
            return self.w2(F.relu(self.w1(x)))

    d_model, d_ff = 64, 256

    swiglu = SwiGLU_FFN(d_model, d_ff)
    relu_ffn = ReLU_FFN(d_model, d_ff)

    x = torch.randn(2, 10, d_model)
    out1 = swiglu(x)
    out2 = relu_ffn(x)

    swiglu_params = sum(p.numel() for p in swiglu.parameters())
    relu_params = sum(p.numel() for p in relu_ffn.parameters())

    print(f"  d_model={d_model}, d_ff={d_ff}")
    print(f"  SwiGLU 输出: {tuple(out1.shape)}, 参数量: {swiglu_params:,}")
    print(f"  ReLU FFN 输出: {tuple(out2.shape)}, 参数量: {relu_params:,}")
    print(f"  SwiGLU多一个W3矩阵，参数量多50%，但效果更好")


def exercise3():
    """练习3：简化版GPT模型"""
    print("--- 练习3：Mini GPT模型 ---\n")

    class MiniGPT(nn.Module):
        def __init__(self, vocab_size, d_model, num_heads, num_layers, max_len=128):
            super().__init__()
            self.token_emb = nn.Embedding(vocab_size, d_model)
            self.pos_emb = nn.Embedding(max_len, d_model)

            self.layers = nn.ModuleList([
                nn.TransformerDecoderLayer(
                    d_model=d_model,
                    nhead=num_heads,
                    dim_feedforward=d_model * 4,
                    batch_first=True
                ) for _ in range(num_layers)
            ])
            self.norm = nn.LayerNorm(d_model)
            self.head = nn.Linear(d_model, vocab_size, bias=False)

        def forward(self, x):
            B, L = x.shape
            positions = torch.arange(L, device=x.device).unsqueeze(0)
            h = self.token_emb(x) + self.pos_emb(positions)

            # 因果遮蔽
            mask = nn.Transformer.generate_square_subsequent_mask(L, device=x.device)

            for layer in self.layers:
                h = layer(h, h, tgt_mask=mask, memory_mask=mask)

            h = self.norm(h)
            logits = self.head(h)
            return logits

    model = MiniGPT(
        vocab_size=1000,
        d_model=64,
        num_heads=4,
        num_layers=2
    )

    x = torch.randint(0, 1000, (4, 20))
    logits = model(x)

    total = sum(p.numel() for p in model.parameters())
    print(f"  Mini GPT 配置:")
    print(f"    vocab_size=1000, d_model=64, heads=4, layers=2")
    print(f"    总参数量: {total:,}")
    print(f"  输入: {tuple(x.shape)} (batch, seq_len)")
    print(f"  输出: {tuple(logits.shape)} (batch, seq_len, vocab_size)")

    # 生成下一个token
    next_token_logits = logits[:, -1, :]
    next_token = torch.argmax(next_token_logits, dim=-1)
    print(f"  预测的下一个token: {next_token.tolist()}")


def exercise4():
    """练习4：温度采样与Top-k/Top-p"""
    print("--- 练习4：生成策略 ---\n")

    torch.manual_seed(42)
    vocab_size = 10
    logits = torch.randn(vocab_size)

    # 词表
    words = ['猫', '狗', '鸟', '鱼', '树', '花', '山', '水', '云', '风']

    print(f"  原始logits: {logits.numpy().round(2)}")

    # 1. 贪心
    greedy = torch.argmax(logits)
    print(f"\n  贪心搜索: {words[greedy]}")

    # 2. 不同温度
    for temp in [0.1, 0.5, 1.0, 2.0]:
        probs = F.softmax(logits / temp, dim=0)
        top3_idx = torch.topk(probs, 3).indices
        top3 = [(words[i], f"{probs[i]:.3f}") for i in top3_idx]
        print(f"  温度={temp}: top3 = {top3}")

    # 3. Top-k 采样
    k = 3
    top_k_logits = logits.clone()
    top_k_vals, top_k_idx = torch.topk(logits, k)
    mask = torch.ones_like(logits, dtype=bool)
    mask[top_k_idx] = False
    top_k_logits[mask] = float('-inf')
    top_k_probs = F.softmax(top_k_logits, dim=0)
    print(f"\n  Top-k(k={k}) 候选: {[(words[i], f'{top_k_probs[i]:.3f}') for i in top_k_idx]}")

    # 4. Top-p 采样
    p_threshold = 0.8
    sorted_probs, sorted_idx = torch.sort(F.softmax(logits, dim=0), descending=True)
    cumsum = torch.cumsum(sorted_probs, dim=0)
    cutoff = (cumsum <= p_threshold).sum().item() + 1
    top_p_idx = sorted_idx[:cutoff]
    print(f"  Top-p(p={p_threshold}) 候选({cutoff}个): {[words[i] for i in top_p_idx]}")


def exercise5():
    """练习5：模型规模对比"""
    print("--- 练习5：模型规模计算 ---\n")

    def count_params(vocab_size, d_model, num_heads, num_layers, d_ff=None):
        if d_ff is None:
            d_ff = d_model * 4

        # Embedding
        emb = vocab_size * d_model

        # 每层 Transformer
        attn = 4 * d_model * d_model  # Q,K,V,O 投影
        ffn = 2 * d_model * d_ff + d_model * d_ff  # SwiGLU: W1+W2+W3
        norm = 2 * d_model  # 两个 RMSNorm
        per_layer = attn + ffn + norm

        # 总计
        total = emb + num_layers * per_layer + d_model  # +最终norm
        return total

    configs = {
        "Mini (练习用)": (1000, 64, 4, 2),
        "Small (类GPT-1)": (32000, 768, 12, 12),
        "Medium (类GPT-2)": (32000, 1024, 16, 24),
        "Llama3-8B": (128256, 4096, 32, 32),
        "Llama3-70B": (128256, 8192, 64, 80),
    }

    print(f"  {'模型':<20} {'参数量':>15} {'显存(FP16)':>12}")
    print(f"  {'-'*50}")
    for name, (v, d, h, l) in configs.items():
        params = count_params(v, d, h, l)
        memory_gb = params * 2 / (1024 ** 3)  # FP16
        if params >= 1e9:
            param_str = f"{params/1e9:.1f}B"
        elif params >= 1e6:
            param_str = f"{params/1e6:.1f}M"
        else:
            param_str = f"{params/1e3:.1f}K"
        print(f"  {name:<20} {param_str:>15} {memory_gb:>10.2f} GB")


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
