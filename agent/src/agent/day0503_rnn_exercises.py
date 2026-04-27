"""5.3 RNN模型原理、序列模型入门 练习题"""
import numpy as np
import torch
import torch.nn as nn


def exercise1():
    """练习1：手动实现简单RNN前向传播"""
    print("--- 练习1：手动实现RNN ---\n")

    np.random.seed(42)

    # 参数
    input_size = 3
    hidden_size = 4
    seq_len = 5

    # 随机初始化权重
    W_xh = np.random.randn(input_size, hidden_size) * 0.1
    W_hh = np.random.randn(hidden_size, hidden_size) * 0.1
    b_h = np.zeros(hidden_size)

    # 输入序列
    X = np.random.randn(seq_len, input_size)

    # 前向传播
    h = np.zeros(hidden_size)  # 初始隐状态
    print(f"  输入形状: ({seq_len}, {input_size})")
    print(f"  隐状态维度: {hidden_size}")
    print()

    all_h = []
    for t in range(seq_len):
        h = np.tanh(X[t] @ W_xh + h @ W_hh + b_h)
        all_h.append(h.copy())
        print(f"  时间步{t}: h = [{', '.join(f'{v:.3f}' for v in h)}]")

    print(f"\n  最终隐状态可以用于分类等下游任务")


def exercise2():
    """练习2：PyTorch RNN 基本使用"""
    print("--- 练习2：PyTorch RNN ---\n")

    # RNN
    rnn = nn.RNN(input_size=10, hidden_size=20, num_layers=1, batch_first=True)
    x = torch.randn(3, 5, 10)  # (batch=3, seq=5, features=10)
    output, h_n = rnn(x)
    print(f"  RNN:")
    print(f"    输入: {tuple(x.shape)}")
    print(f"    输出: {tuple(output.shape)} (每步隐状态)")
    print(f"    h_n:  {tuple(h_n.shape)} (最终隐状态)")

    # LSTM
    lstm = nn.LSTM(input_size=10, hidden_size=20, num_layers=2, batch_first=True)
    output, (h_n, c_n) = lstm(x)
    print(f"\n  LSTM (2层):")
    print(f"    输出: {tuple(output.shape)}")
    print(f"    h_n:  {tuple(h_n.shape)}")
    print(f"    c_n:  {tuple(c_n.shape)} (细胞状态)")

    # GRU
    gru = nn.GRU(input_size=10, hidden_size=20, num_layers=1, batch_first=True)
    output, h_n = gru(x)
    print(f"\n  GRU:")
    print(f"    输出: {tuple(output.shape)}")
    print(f"    h_n:  {tuple(h_n.shape)}")

    # 双向 LSTM
    bilstm = nn.LSTM(10, 20, batch_first=True, bidirectional=True)
    output, (h_n, c_n) = bilstm(x)
    print(f"\n  双向LSTM:")
    print(f"    输出: {tuple(output.shape)} (hidden×2)")
    print(f"    h_n:  {tuple(h_n.shape)} (2个方向)")


def exercise3():
    """练习3：LSTM文本分类模型"""
    print("--- 练习3：LSTM文本分类 ---\n")

    class TextClassifier(nn.Module):
        def __init__(self, vocab_size, embed_dim, hidden_dim, num_classes):
            super().__init__()
            self.embedding = nn.Embedding(vocab_size, embed_dim)
            self.lstm = nn.LSTM(embed_dim, hidden_dim, batch_first=True)
            self.fc = nn.Linear(hidden_dim, num_classes)

        def forward(self, x):
            embedded = self.embedding(x)
            output, (h_n, c_n) = self.lstm(embedded)
            logits = self.fc(h_n.squeeze(0))
            return logits

    model = TextClassifier(vocab_size=1000, embed_dim=64, hidden_dim=128, num_classes=2)

    # 模拟输入
    batch = torch.randint(0, 1000, (16, 30))  # 16句话，每句30个词
    output = model(batch)

    print(f"  模型结构:")
    total_params = sum(p.numel() for p in model.parameters())
    for name, param in model.named_parameters():
        print(f"    {name}: {tuple(param.shape)}")
    print(f"  总参数量: {total_params:,}")
    print(f"\n  输入: {tuple(batch.shape)} (batch, seq_len)")
    print(f"  输出: {tuple(output.shape)} (batch, num_classes)")


def exercise4():
    """练习4：序列预测 - 正弦波"""
    print("--- 练习4：LSTM正弦波预测 ---\n")

    # 生成正弦波数据
    t = np.linspace(0, 20 * np.pi, 1000)
    data = np.sin(t)

    # 创建序列数据：用前10个点预测下一个点
    seq_len = 10
    X, y = [], []
    for i in range(len(data) - seq_len):
        X.append(data[i:i + seq_len])
        y.append(data[i + seq_len])

    X = torch.FloatTensor(X).unsqueeze(-1)  # (samples, seq_len, 1)
    y = torch.FloatTensor(y)

    # 划分
    split = int(len(X) * 0.8)
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    # 简单LSTM模型
    class SinePredictor(nn.Module):
        def __init__(self):
            super().__init__()
            self.lstm = nn.LSTM(1, 32, batch_first=True)
            self.fc = nn.Linear(32, 1)

        def forward(self, x):
            out, _ = self.lstm(x)
            return self.fc(out[:, -1, :]).squeeze(-1)

    model = SinePredictor()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    criterion = nn.MSELoss()

    # 训练
    for epoch in range(50):
        model.train()
        pred = model(X_train)
        loss = criterion(pred, y_train)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        if (epoch + 1) % 10 == 0:
            model.eval()
            with torch.no_grad():
                test_pred = model(X_test)
                test_loss = criterion(test_pred, y_test)
            print(f"  Epoch {epoch+1}: 训练Loss={loss.item():.6f}, 测试Loss={test_loss.item():.6f}")

    # 评估
    model.eval()
    with torch.no_grad():
        pred = model(X_test)
        mse = criterion(pred, y_test).item()
    print(f"\n  最终测试MSE: {mse:.6f}")
    print(f"  前5个预测 vs 真实:")
    for i in range(5):
        print(f"    预测: {pred[i].item():.4f}, 真实: {y_test[i].item():.4f}")


def exercise5():
    """练习5：理解门控机制"""
    print("--- 练习5：LSTM门控可视化 ---\n")

    # 创建单步 LSTM 并观察门的值
    lstm_cell = nn.LSTMCell(input_size=4, hidden_size=8)

    # 模拟输入
    torch.manual_seed(42)
    x = torch.randn(1, 4)
    h = torch.zeros(1, 8)
    c = torch.zeros(1, 8)

    # 手动获取门的值
    with torch.no_grad():
        gates = x @ lstm_cell.weight_ih.T + h @ lstm_cell.weight_hh.T
        gates += lstm_cell.bias_ih + lstm_cell.bias_hh

        # 分割成4个门
        i_gate, f_gate, g_gate, o_gate = gates.chunk(4, dim=1)

        i_gate = torch.sigmoid(i_gate)  # 输入门
        f_gate = torch.sigmoid(f_gate)  # 遗忘门
        g_gate = torch.tanh(g_gate)     # 候选值
        o_gate = torch.sigmoid(o_gate)  # 输出门

        c_new = f_gate * c + i_gate * g_gate  # 新细胞状态
        h_new = o_gate * torch.tanh(c_new)    # 新隐状态

    print(f"  遗忘门 f (决定丢弃多少旧信息):")
    print(f"    {f_gate.squeeze().numpy().round(3)}")
    print(f"    均值: {f_gate.mean().item():.3f}")

    print(f"\n  输入门 i (决定接受多少新信息):")
    print(f"    {i_gate.squeeze().numpy().round(3)}")
    print(f"    均值: {i_gate.mean().item():.3f}")

    print(f"\n  输出门 o (决定输出多少):")
    print(f"    {o_gate.squeeze().numpy().round(3)}")
    print(f"    均值: {o_gate.mean().item():.3f}")

    print(f"\n  门的值在0~1之间，接近1=完全打开，接近0=完全关闭")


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
