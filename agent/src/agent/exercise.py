import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)
N = 300

# Two interleaving half-moons (nonlinearly separable)
theta1 = np.linspace(0, np.pi, N)
theta2 = np.linspace(0, np.pi, N)
x1 = np.column_stack([np.cos(theta1), np.sin(theta1)]) + np.random.randn(N,2)*0.1
x2 = np.column_stack([np.cos(theta2)+0.5, -np.sin(theta2)+0.5]) + np.random.randn(N,2)*0.1
X = np.vstack([x1, x2])
y = np.array([0]*N + [1]*N)

# ReLU MLP: 2 -> 64 -> 1 (much stronger than sigmoid)
def relu(z): return np.maximum(0, z)

W1 = np.random.randn(2, 64) * np.sqrt(2/2)  # He init
b1 = np.zeros(64)
W2 = np.random.randn(64, 1) * np.sqrt(2/64)
b2 = np.zeros(1)

for epoch in range(500):
    # Forward
    h = relu(X @ W1 + b1)
    logits = (h @ W2 + b2).flatten()
    # Sigmoid output
    o = 1 / (1 + np.exp(-np.clip(logits, -500, 500)))

    # Backward (with ReLU derivative)
    do = (o - y) * o * (1 - o)
    relu_mask = (X @ W1 + b1 > 0).astype(float)
    dh = np.outer(do, W2.flatten()) * relu_mask

    lr = 2.0
    W2 -= lr * (h.T @ do.reshape(-1,1)) / len(y)
    b2 -= lr * do.mean()
    W1 -= lr * (X.T @ dh) / len(y)
    b1 -= lr * dh.mean(axis=0)

# Plot
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))

# Left: single neuron (linear boundary)
w_lin = np.zeros(2); b_lin = 0
for _ in range(200):
    z = X @ w_lin + b_lin
    a = 1/(1+np.exp(-np.clip(z,-500,500)))
    w_lin -= 1.0 * X.T @ (a-y) / len(y)
    b_lin -= 1.0 * (a-y).mean()
lin_acc = ((a > 0.5) == y).mean()

xx, yy = np.meshgrid(np.linspace(-1.5, 2, 200), np.linspace(-1, 1.8, 200))
grid = np.column_stack([xx.ravel(), yy.ravel()])
zz_lin = (1/(1+np.exp(-np.clip(grid @ w_lin + b_lin, -500, 500)))).reshape(xx.shape)
ax1.contourf(xx, yy, zz_lin, levels=20, cmap='RdYlBu', alpha=0.3)
ax1.contour(xx, yy, zz_lin, levels=[0.5], colors='black', linewidths=2, linestyles='--')
ax1.scatter(x1[:,0], x1[:,1], c='#EF4444', s=20, alpha=0.7)
ax1.scatter(x2[:,0], x2[:,1], c='#3B82F6', s=20, alpha=0.7)
ax1.set_title(f'Single neuron: {lin_acc:.0%}', fontsize=15, fontweight='bold')
ax1.set_aspect('equal'); ax1.grid(True, alpha=0.2)

# Right: MLP (curved boundary)
hh = relu(grid @ W1 + b1)
zz_mlp = (1/(1+np.exp(-np.clip((hh @ W2 + b2).flatten(), -500, 500)))).reshape(xx.shape)
mlp_acc = ((o > 0.5) == y).mean()
ax2.contourf(xx, yy, zz_mlp, levels=30, cmap='RdYlBu', alpha=0.5)
ax2.contour(xx, yy, zz_mlp, levels=[0.5], colors='black', linewidths=2)
ax2.scatter(x1[:,0], x1[:,1], c='#EF4444', s=20, alpha=0.7)
ax2.scatter(x2[:,0], x2[:,1], c='#3B82F6', s=20, alpha=0.7)
ax2.set_title(f'2-layer MLP: {mlp_acc:.0%}', fontsize=15, fontweight='bold',
              color='#10B981' if mlp_acc > 0.9 else '#DC2626')
ax2.set_aspect('equal'); ax2.grid(True, alpha=0.2)

fig.suptitle('Same data, different power: line vs curve', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.show()
print("=" * 55)
print(f"  Single neuron: {lin_acc:.0%} (can only draw a straight line)")
print(f"  2-layer MLP:   {mlp_acc:.0%} (draws a curved boundary)")
print("=" * 55)
print()
print("  64 hidden neurons with ReLU, each draws a line segment.")
print("  Combined, they form any shape needed to separate the data.")
print("  This is the power of DEPTH.")