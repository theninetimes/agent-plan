#!/bin/bash
# 4.27 Vim编辑器、虚拟环境配置 练习题

echo "=========================================="
echo "练习1：Vim 基础操作练习"
echo "=========================================="

# 创建练习文件
mkdir -p /tmp/vim_practice
cat > /tmp/vim_practice/practice.txt << 'CONTENT'
Hello World
This is line 2
Python is great
Data Science is fun
Machine Learning rocks
Deep Learning is amazing
Hello Python
Goodbye World
The quick brown fox
jumps over the lazy dog
CONTENT

echo "练习文件已创建：/tmp/vim_practice/practice.txt"
echo ""
echo "请用 vim 打开文件完成以下任务："
echo "  vim /tmp/vim_practice/practice.txt"
echo ""
echo "任务列表："
echo "  1. 用 /Hello 搜索 Hello，按 n 跳到下一个"
echo "  2. 用 dd 删除第3行"
echo "  3. 用 yy 复制第1行，p 粘贴到最后"
echo "  4. 用 :%s/Hello/Hi/g 全局替换"
echo "  5. 用 :set number 显示行号"
echo "  6. 用 Ctrl+v 进入块模式，选中前5行行首，I 插入 '# '"
echo "  7. 用 u 撤销，Ctrl+r 重做"
echo "  8. 用 :wq 保存退出"


echo ""
echo "=========================================="
echo "练习2：Vim 配置"
echo "=========================================="

# 创建一个基础 .vimrc（如果不存在）
if [ ! -f ~/.vimrc ]; then
    cat > ~/.vimrc << 'VIMRC'
set number
set tabstop=4
set shiftwidth=4
set expandtab
set autoindent
set hlsearch
set incsearch
set cursorline
set encoding=utf-8
syntax on
VIMRC
    echo "已创建 ~/.vimrc 基础配置"
else
    echo "~/.vimrc 已存在，跳过创建"
fi
echo "当前 .vimrc 内容："
cat ~/.vimrc


echo ""
echo "=========================================="
echo "练习3：Python 虚拟环境（venv）"
echo "=========================================="

PRACTICE_DIR="/tmp/vim_practice/myproject"
mkdir -p "$PRACTICE_DIR"
cd "$PRACTICE_DIR"

echo "1. 创建虚拟环境..."
python3 -m venv .venv
echo "   虚拟环境已创建：$PRACTICE_DIR/.venv"

echo ""
echo "2. 激活虚拟环境..."
source .venv/bin/activate
echo "   当前 Python 路径：$(which python)"
echo "   Python 版本：$(python --version)"

echo ""
echo "3. 安装包..."
pip install requests --quiet
echo "   已安装 requests"

echo ""
echo "4. 查看已安装的包..."
pip list

echo ""
echo "5. 导出 requirements.txt..."
pip freeze > requirements.txt
echo "   requirements.txt 内容："
cat requirements.txt

echo ""
echo "6. 退出虚拟环境..."
deactivate
echo "   已退出，当前 Python 路径：$(which python3)"


echo ""
echo "=========================================="
echo "练习4：模拟项目环境管理"
echo "=========================================="

PROJECT_A="/tmp/vim_practice/project_a"
PROJECT_B="/tmp/vim_practice/project_b"
mkdir -p "$PROJECT_A" "$PROJECT_B"

# 项目A：数据分析项目
echo "--- 项目A：数据分析 ---"
cd "$PROJECT_A"
python3 -m venv .venv
source .venv/bin/activate

# 创建 requirements.txt
cat > requirements.txt << 'REQ'
numpy
pandas
REQ
pip install -r requirements.txt --quiet
echo "项目A 已安装的包："
pip list --format=columns | grep -E "numpy|pandas"
deactivate

# 项目B：Web项目
echo ""
echo "--- 项目B：Web开发 ---"
cd "$PROJECT_B"
python3 -m venv .venv
source .venv/bin/activate

cat > requirements.txt << 'REQ'
flask
requests
REQ
pip install -r requirements.txt --quiet
echo "项目B 已安装的包："
pip list --format=columns | grep -E "flask|requests"
deactivate

echo ""
echo "两个项目的环境完全独立！"
echo "项目A (.venv)：numpy, pandas"
echo "项目B (.venv)：flask, requests"


echo ""
echo "=========================================="
echo "练习5：pip 常用操作"
echo "=========================================="

cd /tmp/vim_practice/myproject
source .venv/bin/activate

echo "1. 查看包信息："
pip show requests

echo ""
echo "2. 升级包："
pip install --upgrade requests --quiet
echo "   requests 已升级到最新版"

echo ""
echo "3. 卸载包："
pip uninstall requests -y --quiet
echo "   requests 已卸载"

echo ""
echo "4. 重新从 requirements.txt 安装："
pip install -r requirements.txt --quiet
echo "   已恢复安装"

echo ""
echo "5. 导出最终环境："
pip freeze > requirements.txt
echo "   最终 requirements.txt："
cat requirements.txt

deactivate


echo ""
echo "=========================================="
echo "清理练习文件"
echo "=========================================="
rm -rf /tmp/vim_practice
echo "练习文件已清理"
echo ""
echo "全部练习完成！"
