#!/bin/bash
# 4.26 Linux常用命令、文件权限管理 练习题
# 在终端中逐步执行以下命令，观察输出结果

echo "=========================================="
echo "练习1：目录与文件基础操作"
echo "=========================================="

# 1. 创建练习用的目录结构
mkdir -p /tmp/linux_practice/{project/{src,docs,tests},data,logs}
echo "创建目录结构："
ls -R /tmp/linux_practice/

# 2. 创建一些测试文件
echo "Hello World" > /tmp/linux_practice/project/src/main.py
echo "print('test')" > /tmp/linux_practice/project/tests/test_main.py
echo "# README" > /tmp/linux_practice/project/docs/README.md
echo "log line 1" > /tmp/linux_practice/logs/app.log
echo "log line 2" >> /tmp/linux_practice/logs/app.log
echo "error: something failed" >> /tmp/linux_practice/logs/app.log
echo "log line 3" >> /tmp/linux_practice/logs/app.log
echo "error: timeout" >> /tmp/linux_practice/logs/app.log

echo ""
echo "创建的文件："
find /tmp/linux_practice -type f

# 3. 复制和移动
cp /tmp/linux_practice/project/src/main.py /tmp/linux_practice/project/src/main_backup.py
mv /tmp/linux_practice/project/docs/README.md /tmp/linux_practice/project/README.md

echo ""
echo "复制和移动后："
find /tmp/linux_practice/project -type f


echo ""
echo "=========================================="
echo "练习2：文件查看与统计"
echo "=========================================="

# 1. 创建一个较大的测试文件
for i in $(seq 1 50); do
    echo "Line $i: This is test content with number $((RANDOM % 100))" >> /tmp/linux_practice/data/numbers.txt
done

# 2. 查看前5行和后5行
echo "前5行："
head -n 5 /tmp/linux_practice/data/numbers.txt
echo ""
echo "后5行："
tail -n 5 /tmp/linux_practice/data/numbers.txt

# 3. 统计行数、单词数、字节数
echo ""
echo "文件统计："
wc /tmp/linux_practice/data/numbers.txt

# 4. 排序（按第6列数值）并取最大的5个
echo ""
echo "按数值排序 TOP5："
sort -t' ' -k6 -n /tmp/linux_practice/data/numbers.txt | tail -5


echo ""
echo "=========================================="
echo "练习3：搜索与过滤"
echo "=========================================="

# 1. 在日志中搜索 error
echo "日志中的错误："
grep -n "error" /tmp/linux_practice/logs/app.log

# 2. 统计错误行数
echo ""
echo "错误行数："
grep -c "error" /tmp/linux_practice/logs/app.log

# 3. 查找所有 .py 文件
echo ""
echo "所有 .py 文件："
find /tmp/linux_practice -name "*.py"

# 4. 在所有 .py 文件中搜索 print
echo ""
echo "包含 print 的 .py 文件："
find /tmp/linux_practice -name "*.py" -exec grep -l "print" {} \;

# 5. 查找大于0字节的文件并显示大小
echo ""
echo "各文件大小："
find /tmp/linux_practice -type f -exec ls -lh {} \; | awk '{print $5, $NF}'


echo ""
echo "=========================================="
echo "练习4：权限管理"
echo "=========================================="

# 1. 查看当前文件权限
echo "当前权限："
ls -l /tmp/linux_practice/project/src/main.py

# 2. 添加执行权限
chmod u+x /tmp/linux_practice/project/src/main.py
echo ""
echo "添加执行权限后："
ls -l /tmp/linux_practice/project/src/main.py

# 3. 设置为 644
chmod 644 /tmp/linux_practice/project/src/main.py
echo ""
echo "设置644后："
ls -l /tmp/linux_practice/project/src/main.py

# 4. 设置为 755（脚本常用）
chmod 755 /tmp/linux_practice/project/src/main.py
echo ""
echo "设置755后："
ls -l /tmp/linux_practice/project/src/main.py

# 5. 练习理解权限数字
echo ""
echo "权限对照练习："
echo "  rwxr-xr-x = 755"
echo "  rw-r--r-- = 644"
echo "  rwx------ = 700"
echo "  rw-rw-r-- = 664"
echo "  rwxr-x--- = 750"


echo ""
echo "=========================================="
echo "练习5：管道与重定向综合"
echo "=========================================="

# 1. 统计 numbers.txt 中包含特定数字的行数
echo "包含数字 5 的行数："
grep -c "5" /tmp/linux_practice/data/numbers.txt

# 2. 提取所有数字并排序去重
echo ""
echo "提取的唯一数字（前10个）："
grep -oE '[0-9]+' /tmp/linux_practice/data/numbers.txt | sort -n | uniq | head -10

# 3. 统计每个数字出现的次数（TOP5）
echo ""
echo "出现次数 TOP5："
grep -oE '[0-9]+' /tmp/linux_practice/data/numbers.txt | sort | uniq -c | sort -rn | head -5

# 4. 将所有错误日志提取到单独文件
grep "error" /tmp/linux_practice/logs/app.log > /tmp/linux_practice/logs/errors.log
echo ""
echo "提取的错误日志："
cat /tmp/linux_practice/logs/errors.log

# 5. 生成目录大小报告
echo ""
echo "目录大小报告："
du -sh /tmp/linux_practice/*

# 6. 综合管道：找出所有 Python 文件，统计总行数
echo ""
echo "所有 .py 文件总行数："
find /tmp/linux_practice -name "*.py" -exec cat {} \; | wc -l


echo ""
echo "=========================================="
echo "清理练习文件"
echo "=========================================="
rm -rf /tmp/linux_practice
echo "练习文件已清理"
echo ""
echo "全部练习完成！"
