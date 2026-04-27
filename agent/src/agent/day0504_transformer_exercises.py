"""5.4 Transformer架构、注意力机制 练习题"""
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import math


def exercise1():
    """练习1：手动实现缩放点积注意力"""
    print("--- 练习1：手动实现注意力 ---\n")

    np.random.seed(42)
    seq_len = 4
    d_k = 3

    Q = np.array([[1, 0, 1], [0, 1, 0], [1, 1, 0], [0, 0, 1]], dtype=float)
    K = np.array([[1, 1, 0], [0, 1, 1], [1, 0, 1], [1, 1, 1]], dtype=float)
    V = np.array([[1, 2], [3, 4], [5, 6], [7, 8]], dtype=float)

    print(f"  Q (查询):\n{Q}")
    print(f"  K (键):\n{K}")
    print(f"  V (值):\n{V}")

    # 1. Q × K^T
    scores = Q @ K.T
    print(f"\n  Q×K^T (原始分数):\n{scores}")

    # 2. 缩放
    scores_scaled = scores / np.sqrt(d_k)
    print(f"\n  缩放后 (÷√{d_k}):\n{np.round(scores_scaled, 3)}")

    # 3. Softmax
    def softmax(x):
        e = np.exp(x - np.max(x, axis=-1, keepdims=True))
        return e / np.sum(e, axis=-1, keepdims=True)

    weights = softmax(scores_scaled)
    print(f"\n  注意力权重 (softmax):\n{np.round(weights, 3)}")
    print(f"  每行之和: {np.round(weights.sum(axis=1), 3)}")

    # 4. 加权求和
    output = weights @ V
    print(f"\n  输出 (权重×V):\n{np.round(output, 3)}")


def exercise2():
    """练习2：PyTorch实现自注意力"""
    print("--- 练习2：PyTorch自注意力 ---\n")

    class SelfAttention(nn.Module):
        def __init__(self, d_model):
            super().__init__()
            self.d_model = d_model
            self.W_q = nn.Linear(d_model, d_model, bias=False)
            self.W_k = nn.Linear(d_model, d_model, bias=False)
            self.W_v = nn.Linear(d_model, d_model, bias=False)

        def forward(self, x, mask=None):
            Q = self.W_q(x)
            K = self.W_k(x)
            V = self.W_v(x)

            scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(self.d_model)
            if mask is not None:
                scores = scores.masked_fill(mask == 0, float('-inf'))
            weights = F.softmax(scores, dim=-1)
            output = torch.matmul(weights, V)
            return output, weights

    d_model = 8
    seq_len = 4
    attn = SelfAttention(d_model)

    x = torch.randn(1, seq_len, d_model)
    output, weights = attn(x)

    print(f"  输入: {tuple(x.shape)}")
    print(f"  输出: {tuple(output.shape)}")
    print(f"  注意力权重: {tuple(weights.shape)}")
    print(f"  权重矩阵 (每个词对所有词的注意力):")
    print(f"  {weights.squeeze().detach().numpy().round(3)}")


def exercise3():
    """练习3：多头注意力"""
    print("--- 练习3：多头注意力 ---\n")

    class MultiHeadAttention(nn.Module):
        def __init__(self, d_model, num_heads):
            super().__init__()
            self.num_heads = num_heads
            self.d_k = d_model // num_heads
            self.W_q = nn.Linear(d_model, d_model, bias=False)
            self.W_k = nn.Linear(d_model, d_model, bias=False)
            self.W_v = nn.Linear(d_model, d_model, bias=False)
            self.W_o = nn.Linear(d_model, d_model, bias=False)

        def forward(self, x, mask=None):
            B, L, D = x.shape
            Q = self.W_q(x).view(B, L, self.num_heads, self.d_k).transpose(1, 2)
            K = self.W_k(x).view(B, L, self.num_heads, self.d_k).transpose(1, 2)
            V = self.W_v(x).view(B, L, self.num_heads, self.d_k).transpose(1, 2)

            scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(self.d_k)
            if mask is not None:
                scores = scores.masked_fill(mask == 0, float('-inf'))
            weights = F.softmax(scores, dim=-1)
            out = torch.matmul(weights, V)

            out = out.transpose(1, 2).contiguous().view(B, L, D)
            return self.W_o(out), weights

    d_model, num_heads = 32, 4
    mha = MultiHeadAttention(d_model, num_heads)
    x = torch.randn(2, 6, d_model)
    output, weights = mha(x)

    print(f"  d_model={d_model}, num_heads={num_heads}, d_k={d_model//num_heads}")
    print(f"  输入: {tuple(x.shape)}")
    print(f"  输出: {tuple(output.shape)}")
    print(f"  注意力权重: {tuple(weights.shape)} (batch, heads, seq, seq)")

    total = sum(p.numel() for p in mha.parameters())
    print(f"  参数量: {total:,}")


def exercise4():
    """练习4：位置编码"""
    print("--- 练习4：位置编码 ---\n")

    class PositionalEncoding(nn.Module):
        def __init__(self, d_model, max_len=100):
            super().__init__()
            pe = torch.zeros(max_len, d_model)
            position = torch.arange(0, max_len).unsqueeze(1).float()
            div_term = torch.exp(torch.arange(0, d_model, 2).float() * -(math.log(10000.0) / d_model))
            pe[:, 0::2] = torch.sin(position * div_term)
            pe[:, 1::2] = torch.cos(position * div_term)
            self.register_buffer('pe', pe.unsqueeze(0))

        def forward(self, x):
            return x + self.pe[:, :x.size(1)]

    d_model = 16
    pe = PositionalEncoding(d_model)
    x = torch.zeros(1, 10, d_model)
    encoded = pe(x)

    print(f"  d_model={d_model}, seq_len=10")
    print(f"  位置0的编码 (前8维): {encoded[0, 0, :8].numpy().round(3)}")
    print(f"  位置1的编码 (前8维): {encoded[0, 1, :8].numpy().round(3)}")
    print(f"  位置9的编码 (前8维): {encoded[0, 9, :8].numpy().round(3)}")

    # 位置之间的余弦相似度
    pe_matrix = encoded.squeeze().detach()
    sims = F.cosine_similarity(pe_matrix.unsqueeze(1), pe_matrix.unsqueeze(0), dim=2)
    print(f"\n  位置间余弦相似度 (部分):")
    print(f"  pos0-pos1: {sims[0,1]:.3f}")
    print(f"  pos0-pos5: {sims[0,5]:.3f}")
    print(f"  pos0-pos9: {sims[0,9]:.3f}")
    print(f"  距离越远，相似度越低")


def exercise5():
    """练习5：Causal Mask (因果遮蔽)"""
    print("--- 练习5：因果遮蔽 ---\n")

    seq_len = 5

    # 创建因果遮蔽
    mask = torch.tril(torch.ones(seq_len, seq_len))
    print(f"  因果遮蔽矩阵 (下三角):")
    print(f"  {mask.numpy().astype(int)}")
    print(f"  1=可以关注, 0=不能关注(未来位置)")

    # 带遮蔽的注意力
    torch.manual_seed(42)
    d_k = 4
    Q = torch.randn(1, seq_len, d_k)
    K = torch.randn(1, seq_len, d_k)
    V = torch.randn(1, seq_len, d_k)

    scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(d_k)

    print(f"\n  原始注意力分数:")
    print(f"  {scores.squeeze().detach().numpy().round(2)}")

    # 应用遮蔽
    scores_masked = scores.masked_fill(mask.unsqueeze(0) == 0, float('-inf'))
    weights = F.softmax(scores_masked, dim=-1)

    print(f"\n  遮蔽后的注意力权重:")
    w = weights.squeeze().detach().numpy()
    for i in range(seq_len):
        row = [f"{v:.3f}" if v > 0.001 else "  0  " for v in w[i]]
        print(f"  位置{i}: [{', '.join(row)}]")

    print(f"\n  每个位置只能关注自己和之前的位置（GPT的核心约束）")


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
