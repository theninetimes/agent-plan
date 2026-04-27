# 4.27 今日学习：Vim编辑器、虚拟环境配置

## 学习目标
1. 掌握 Vim 的三种模式与切换
2. 熟练使用 Vim 基本编辑操作
3. 掌握 Vim 搜索、替换与常用技巧
4. 理解 Python 虚拟环境的作用
5. 掌握 venv、conda 等虚拟环境工具
6. 了解 pip 包管理与 requirements.txt

---

## 一、Vim 简介

Vim 是 Linux 下最常用的文本编辑器，几乎所有服务器都预装。掌握 Vim 是运维和开发的基本功。

```bash
vim file.txt          # 打开文件（不存在则创建）
vi file.txt           # vi 是 vim 的前身，用法基本相同
```

---

## 二、Vim 三种模式

```
                 i / a / o
  普通模式 ──────────────→ 插入模式
  (Normal)  ←──────────── (Insert)
                  Esc

      │
      │  :
      ↓
  命令行模式
  (Command)
      │
      │  Esc / Enter
      ↓
  回到普通模式
```

- **普通模式（Normal）**：默认模式，用于移动光标、删除、复制粘贴
- **插入模式（Insert）**：输入文字，左下角显示 `-- INSERT --`
- **命令行模式（Command）**：输入命令，如保存、退出、搜索替换

---

## 三、进入与退出

### 3.1 进入插入模式
```
i     光标前插入
I     行首插入
a     光标后插入
A     行尾插入
o     下方新建一行并插入
O     上方新建一行并插入
```

### 3.2 退出 Vim（命令行模式）
```
:w            保存
:q            退出（未修改时）
:wq           保存并退出
:x            同 :wq
ZZ            普通模式下保存退出（大写ZZ）
:q!           强制退出（不保存）
:wq!          强制保存退出
```

**新手最常见问题：不知道怎么退出 Vim**
→ 按 `Esc` 回到普通模式，然后输入 `:q!` 回车

---

## 四、普通模式 - 移动

### 4.1 基本移动
```
h     左移一个字符
j     下移一行
k     上移一行
l     右移一个字符

# 助记：h 在最左边 → 左，l 在最右边 → 右
# j 像向下的钩子 → 下，k 像向上的尖 → 上
```

### 4.2 单词移动
```
w     移到下一个单词开头（word）
b     移到上一个单词开头（back）
e     移到当前/下一个单词结尾（end）
W/B/E 同上，但以空格为分隔（大词）
```

### 4.3 行内移动
```
0     行首（第0列）
^     行首非空字符
$     行尾
f{c}  移到本行下一个字符 c（find）
F{c}  移到本行上一个字符 c
```

### 4.4 屏幕移动
```
gg    文件第一行
G     文件最后一行
{n}G  跳到第 n 行（如 10G 跳到第10行）
:{n}  同上（如 :10）
H     屏幕顶部（High）
M     屏幕中间（Middle）
L     屏幕底部（Low）
Ctrl+f  向下翻页（forward）
Ctrl+b  向上翻页（backward）
Ctrl+d  向下翻半页
Ctrl+u  向上翻半页
```

---

## 五、普通模式 - 编辑

### 5.1 删除
```
x       删除光标处字符
X       删除光标前字符
dd      删除当前行（其实是剪切）
3dd     删除3行
dw      删除到下一个单词开头
d$      删除到行尾
d0      删除到行首
dG      删除到文件末尾
dgg     删除到文件开头
```

### 5.2 复制与粘贴
```
yy      复制当前行（yank）
3yy     复制3行
yw      复制一个单词
y$      复制到行尾
p       在光标后粘贴（paste）
P       在光标前粘贴
```

### 5.3 修改
```
r{c}    替换光标处为字符 c（replace）
R       进入替换模式（持续替换）
cw      删除单词并进入插入模式（change word）
cc      删除整行并进入插入模式
c$      删除到行尾并进入插入模式
C       同 c$
s       删除光标字符并进入插入模式
S       删除整行并进入插入模式
```

### 5.4 撤销与重做
```
u       撤销（undo）
Ctrl+r  重做（redo）
.       重复上一次操作（非常有用！）
```

### 5.5 其他
```
>>      当前行右缩进
<<      当前行左缩进
J       合并当前行和下一行
~       切换大小写
```

---

## 六、搜索与替换

### 6.1 搜索
```
/keyword    向下搜索
?keyword    向上搜索
n           跳到下一个匹配
N           跳到上一个匹配
*           搜索光标所在的单词（向下）
#           搜索光标所在的单词（向上）

# 取消高亮
:noh        或 :nohlsearch
```

### 6.2 替换
```bash
# 替换当前行第一个匹配
:s/old/new

# 替换当前行所有匹配
:s/old/new/g

# 替换全文所有匹配
:%s/old/new/g

# 替换全文，每次确认
:%s/old/new/gc

# 替换指定行范围（第5到10行）
:5,10s/old/new/g

# 正则替换
:%s/\d\+/NUM/g     # 将所有数字替换为 NUM
```

---

## 七、可视模式（Visual）

```
v       字符可视模式（选中字符）
V       行可视模式（选中整行）
Ctrl+v  块可视模式（选中矩形区域）

# 选中后可以：
d       删除选中
y       复制选中
>       右缩进
<       左缩进
:       对选中区域执行命令
```

### 块操作示例（批量注释）
```
1. Ctrl+v 进入块可视模式
2. j/k 选中多行
3. I（大写i）进入插入
4. 输入 # （注释符）
5. 按 Esc，所有选中行前都加上 #
```

---

## 八、Vim 配置

编辑 `~/.vimrc` 文件：
```vim
set number          " 显示行号
set relativenumber  " 相对行号
set tabstop=4       " Tab 显示为4个空格
set shiftwidth=4    " 缩进4个空格
set expandtab       " Tab 转为空格
set autoindent      " 自动缩进
set smartindent     " 智能缩进
set hlsearch        " 搜索高亮
set incsearch       " 增量搜索
set ignorecase      " 搜索忽略大小写
set smartcase       " 有大写时区分大小写
set cursorline      " 高亮当前行
set showmatch       " 括号匹配高亮
set encoding=utf-8  " 编码
syntax on           " 语法高亮
set mouse=a         " 启用鼠标
```

---

## 九、Python 虚拟环境

### 9.1 为什么需要虚拟环境
- 不同项目可能需要不同版本的库
- 避免全局安装导致的版本冲突
- 方便项目迁移和部署

```
全局 Python
├── requests 2.28
├── numpy 1.24
└── pandas 2.0

项目A 虚拟环境          项目B 虚拟环境
├── requests 2.25      ├── requests 2.31
├── numpy 1.21         ├── numpy 1.26
└── flask 2.0          └── django 4.2
```

### 9.2 venv（Python 内置）
```bash
# 创建虚拟环境
python -m venv myenv

# 激活
source myenv/bin/activate       # macOS / Linux
myenv\Scripts\activate          # Windows

# 激活后终端提示符会变：
(myenv) $

# 退出
deactivate

# 删除（直接删目录）
rm -rf myenv
```

### 9.3 venv 使用流程
```bash
# 1. 创建项目目录
mkdir myproject && cd myproject

# 2. 创建虚拟环境
python -m venv .venv          # 约定用 .venv（加.号隐藏）

# 3. 激活
source .venv/bin/activate

# 4. 安装依赖
pip install requests flask pandas

# 5. 导出依赖
pip freeze > requirements.txt

# 6. 查看 requirements.txt
cat requirements.txt
# Flask==3.0.0
# pandas==2.1.0
# requests==2.31.0
# ...

# 7. 其他人克隆项目后恢复环境
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 9.4 conda
```bash
# 创建环境（可指定 Python 版本）
conda create -n myenv python=3.11

# 激活
conda activate myenv

# 退出
conda deactivate

# 查看所有环境
conda env list

# 安装包
conda install numpy pandas

# 导出环境
conda env export > environment.yml

# 从 yml 恢复
conda env create -f environment.yml

# 删除环境
conda env remove -n myenv
```

### 9.5 venv vs conda

| 对比 | venv | conda |
|------|------|-------|
| 来源 | Python 内置 | 需单独安装 |
| Python 版本 | 只能用系统已安装的 | 可以指定任意版本 |
| 包管理 | pip | conda + pip |
| 非Python包 | 不支持 | 支持（如 C 库） |
| 适用场景 | 纯 Python 项目 | 数据科学、需要特定版本 |

---

## 十、pip 包管理

### 10.1 基本用法
```bash
pip install package              # 安装
pip install package==1.2.3       # 安装指定版本
pip install package>=1.2         # 最低版本
pip install -U package           # 升级
pip uninstall package            # 卸载
pip list                         # 已安装的包
pip show package                 # 包的详细信息
pip search keyword               # 搜索（可能不可用）
```

### 10.2 requirements.txt
```bash
# 导出
pip freeze > requirements.txt

# 安装
pip install -r requirements.txt

# 手写 requirements.txt 格式：
# package==1.2.3    精确版本
# package>=1.2.0    最低版本
# package>=1.2,<2.0 版本范围
# package           最新版本
```

### 10.3 换源（加速下载）
```bash
# 临时使用
pip install package -i https://pypi.tuna.tsinghua.edu.cn/simple

# 永久配置
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple

# 常用镜像源
# 清华：https://pypi.tuna.tsinghua.edu.cn/simple
# 阿里：https://mirrors.aliyun.com/pypi/simple
# 豆瓣：https://pypi.doubanio.com/simple
```

---

## Vim 速查表

| 操作 | 按键 |
|------|------|
| 进入插入 | `i`, `a`, `o`, `I`, `A`, `O` |
| 退出插入 | `Esc` |
| 保存退出 | `:wq` 或 `ZZ` |
| 不保存退出 | `:q!` |
| 移动 | `h/j/k/l`, `w/b/e`, `0/$`, `gg/G` |
| 删除 | `x`, `dd`, `dw`, `d$` |
| 复制粘贴 | `yy`, `p`, `P` |
| 撤销/重做 | `u`, `Ctrl+r` |
| 搜索 | `/keyword`, `n`, `N` |
| 替换 | `:%s/old/new/g` |
| 可视模式 | `v`, `V`, `Ctrl+v` |

## 虚拟环境速查表

| 操作 | venv | conda |
|------|------|-------|
| 创建 | `python -m venv .venv` | `conda create -n env python=3.11` |
| 激活 | `source .venv/bin/activate` | `conda activate env` |
| 退出 | `deactivate` | `conda deactivate` |
| 安装包 | `pip install pkg` | `conda install pkg` |
| 导出 | `pip freeze > requirements.txt` | `conda env export > env.yml` |
| 恢复 | `pip install -r requirements.txt` | `conda env create -f env.yml` |
| 删除 | `rm -rf .venv` | `conda env remove -n env` |
