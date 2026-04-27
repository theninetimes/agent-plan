# 4.26 今日学习：Linux常用命令、文件权限管理

## 学习目标
1. 掌握 Linux 文件系统结构
2. 熟练使用文件和目录操作命令
3. 掌握文件查看与搜索命令
4. 理解文件权限体系并能修改权限
5. 掌握用户与权限管理
6. 了解常用系统管理命令

---

## 一、Linux 文件系统结构

```
/                   # 根目录
├── bin/            # 基本命令（ls, cp, mv 等）
├── sbin/           # 系统管理命令（需要root）
├── etc/            # 配置文件
├── home/           # 普通用户主目录
│   └── username/   # 某用户的家目录 ~
├── root/           # root 用户的家目录
├── var/            # 可变数据（日志、缓存）
│   └── log/        # 系统日志
├── tmp/            # 临时文件
├── usr/            # 用户程序
│   ├── bin/        # 用户命令
│   ├── lib/        # 库文件
│   └── local/      # 手动安装的软件
├── opt/            # 第三方软件
├── dev/            # 设备文件
├── proc/           # 进程信息（虚拟文件系统）
└── mnt/            # 挂载点
```

### 路径概念
```bash
# 绝对路径：从根目录开始
/home/user/documents/file.txt

# 相对路径：从当前目录开始
./documents/file.txt    # . 表示当前目录
../documents/file.txt   # .. 表示上级目录

# 特殊路径
~        # 当前用户的家目录
~user    # 指定用户的家目录
-        # 上一次所在的目录
```

---

## 二、目录操作命令

### 2.1 pwd — 显示当前目录
```bash
pwd
# /home/user
```

### 2.2 cd — 切换目录
```bash
cd /home/user       # 进入指定目录
cd ~                # 回到家目录
cd                  # 同上，回到家目录
cd ..               # 回到上级目录
cd ../..            # 回到上两级
cd -                # 回到上一次的目录
```

### 2.3 ls — 列出目录内容
```bash
ls                  # 列出当前目录
ls /etc             # 列出指定目录
ls -l               # 详细信息（权限、大小、时间）
ls -a               # 显示隐藏文件（以.开头的）
ls -la              # 常用组合：详细 + 隐藏
ls -lh              # 人类可读的文件大小（KB, MB）
ls -lt              # 按修改时间排序（最新在前）
ls -lS              # 按文件大小排序（最大在前）
ls -R               # 递归列出子目录
```

**ls -l 输出解读：**
```
-rw-r--r--  1  user  group  4096  Apr 26 10:00  file.txt
│           │  │     │      │     │              │
类型+权限  链接 所有者 所属组 大小   修改时间       文件名
```

### 2.4 mkdir — 创建目录
```bash
mkdir mydir              # 创建目录
mkdir -p a/b/c           # 递归创建多级目录
mkdir -p project/{src,docs,tests}  # 一次创建多个子目录
```

### 2.5 rmdir — 删除空目录
```bash
rmdir mydir              # 只能删除空目录
```

---

## 三、文件操作命令

### 3.1 touch — 创建文件 / 更新时间戳
```bash
touch file.txt           # 文件不存在则创建，存在则更新时间戳
touch file1.txt file2.txt  # 创建多个文件
```

### 3.2 cp — 复制
```bash
cp file.txt backup.txt         # 复制文件
cp file.txt /tmp/              # 复制到目标目录
cp -r mydir/ mydir_backup/     # 递归复制目录（-r 必须）
cp -i file.txt backup.txt      # 覆盖前询问
cp -p file.txt backup.txt      # 保留权限和时间戳
```

### 3.3 mv — 移动 / 重命名
```bash
mv old.txt new.txt             # 重命名
mv file.txt /tmp/              # 移动到 /tmp
mv file.txt /tmp/newname.txt   # 移动并重命名
mv -i file.txt /tmp/           # 覆盖前询问
mv mydir/ /opt/                # 移动目录（不需要 -r）
```

### 3.4 rm — 删除
```bash
rm file.txt                    # 删除文件
rm -i file.txt                 # 删除前确认
rm -r mydir/                   # 递归删除目录
rm -rf mydir/                  # 强制递归删除（危险！不会确认）

# ⚠️ 危险命令，千万不要运行：
# rm -rf /         删除整个系统
# rm -rf ~         删除家目录所有文件
# rm -rf *         删除当前目录所有文件
```

### 3.5 ln — 创建链接
```bash
# 硬链接：指向同一个 inode，删除源文件不影响
ln file.txt hardlink.txt

# 软链接（符号链接）：类似快捷方式，源文件删除则失效
ln -s /path/to/file.txt symlink.txt
ln -s /path/to/dir/ symlink_dir

# 查看链接
ls -l symlink.txt
# lrwxrwxrwx 1 user group 19 Apr 26 10:00 symlink.txt -> /path/to/file.txt
```

---

## 四、文件查看命令

### 4.1 cat — 查看全部内容
```bash
cat file.txt                   # 查看文件
cat -n file.txt                # 显示行号
cat file1.txt file2.txt        # 拼接查看多个文件
cat file1.txt file2.txt > merged.txt  # 合并文件
```

### 4.2 less / more — 分页查看
```bash
less file.txt                  # 分页查看（推荐）
# 操作：空格=下一页，b=上一页，/keyword=搜索，q=退出，g=首行，G=末行

more file.txt                  # 简易分页（只能向前）
```

### 4.3 head / tail — 查看头尾
```bash
head file.txt                  # 前10行（默认）
head -n 20 file.txt            # 前20行
head -n -5 file.txt            # 除最后5行外的所有行

tail file.txt                  # 后10行（默认）
tail -n 20 file.txt            # 后20行
tail -f /var/log/syslog        # 实时追踪文件更新（看日志神器）
tail -f -n 50 app.log          # 显示最后50行并持续追踪
```

### 4.4 wc — 统计
```bash
wc file.txt                    # 行数  单词数  字节数
wc -l file.txt                 # 只统计行数
wc -w file.txt                 # 只统计单词数
wc -c file.txt                 # 只统计字节数
```

### 4.5 sort / uniq — 排序与去重
```bash
sort file.txt                  # 按行排序（字典序）
sort -n file.txt               # 按数值排序
sort -r file.txt               # 逆序
sort -k2 file.txt              # 按第2列排序
sort -t',' -k2 -n file.csv     # 以逗号分隔，按第2列数值排序

sort file.txt | uniq            # 去重（必须先排序！）
sort file.txt | uniq -c         # 去重并统计次数
sort file.txt | uniq -d         # 只显示重复行
```

### 4.6 diff — 比较文件
```bash
diff file1.txt file2.txt       # 比较两个文件的差异
diff -u file1.txt file2.txt    # 统一格式（更易读）
```

---

## 五、搜索命令

### 5.1 find — 查找文件
```bash
# 按名称查找
find /home -name "*.txt"              # 在 /home 下找所有 .txt 文件
find . -name "*.py"                   # 当前目录下找 .py 文件
find . -iname "readme*"              # 不区分大小写

# 按类型查找
find . -type f                       # 只找文件
find . -type d                       # 只找目录
find . -type l                       # 只找符号链接

# 按大小查找
find . -size +10M                    # 大于10MB的文件
find . -size -1k                     # 小于1KB的文件

# 按时间查找
find . -mtime -7                     # 7天内修改过的
find . -mtime +30                    # 30天前修改的

# 组合条件
find . -name "*.log" -size +1M       # .log 且大于1MB
find . -name "*.tmp" -mtime +7       # .tmp 且7天前的

# 找到后执行操作
find . -name "*.tmp" -exec rm {} \;            # 删除所有 .tmp
find . -name "*.py" -exec grep "import" {} \;  # 在 .py 文件中搜索
```

### 5.2 grep — 搜索文件内容
```bash
grep "hello" file.txt                # 搜索包含 hello 的行
grep -i "hello" file.txt             # 不区分大小写
grep -n "hello" file.txt             # 显示行号
grep -r "hello" ./src/               # 递归搜索目录
grep -c "hello" file.txt             # 统计匹配行数
grep -v "hello" file.txt             # 反转匹配（不包含 hello 的行）
grep -l "hello" *.txt                # 只输出匹配的文件名

# 正则表达式
grep -E "^[0-9]+" file.txt           # 以数字开头的行
grep -E "error|warning" app.log      # 包含 error 或 warning
grep -E "^\s*$" file.txt             # 空行

# 常用组合
grep -rn "TODO" ./src/               # 递归搜索代码中的 TODO
grep -rl "import pandas" ./          # 找出导入 pandas 的文件
```

### 5.3 which / whereis — 查找命令位置
```bash
which python                         # 查找命令的可执行文件路径
whereis python                       # 查找命令的所有相关文件
```

---

## 六、文件权限体系

### 6.1 权限表示
```
-rwxr-xr--  1  user  group  4096  Apr 26 10:00  script.sh
│└┬┘└┬┘└┬┘
│ │  │  └── 其他用户（others）：r-- = 只读
│ │  └───── 所属组（group）：r-x = 读+执行
│ └──────── 所有者（user/owner）：rwx = 读+写+执行
└────────── 文件类型：- = 普通文件，d = 目录，l = 链接
```

### 6.2 权限含义

| 权限 | 字母 | 数字 | 对文件 | 对目录 |
|------|------|------|--------|--------|
| 读 | r | 4 | 查看内容 | 列出目录内容（ls） |
| 写 | w | 2 | 修改内容 | 创建/删除目录中的文件 |
| 执行 | x | 1 | 运行程序 | 进入目录（cd） |
| 无 | - | 0 | 无权限 | 无权限 |

### 6.3 数字表示法
每组权限用三位二进制表示，转为一个八进制数字：

```
rwx = 4+2+1 = 7
rw- = 4+2+0 = 6
r-x = 4+0+1 = 5
r-- = 4+0+0 = 4
--- = 0+0+0 = 0

常见权限组合：
755 = rwxr-xr-x  所有者全权限，其他人读+执行（目录/脚本常用）
644 = rw-r--r--  所有者读写，其他人只读（普通文件常用）
700 = rwx------  只有所有者有权限（私密文件）
777 = rwxrwxrwx  所有人全权限（不推荐，不安全）
```

---

## 七、权限管理命令

### 7.1 chmod — 修改权限
```bash
# 数字方式
chmod 755 script.sh              # rwxr-xr-x
chmod 644 file.txt               # rw-r--r--
chmod 700 secret.txt             # rwx------

# 字母方式
chmod u+x script.sh              # 给所有者添加执行权限
chmod g+w file.txt               # 给组添加写权限
chmod o-r file.txt               # 移除其他人的读权限
chmod a+r file.txt               # 给所有人添加读权限（a=all）
chmod u=rwx,g=rx,o=r file.txt    # 精确设置

# u=user(所有者) g=group(组) o=others(其他) a=all(所有)
# +=添加 -=移除 ==设置

# 递归修改目录
chmod -R 755 mydir/              # 目录及其所有内容
```

### 7.2 chown — 修改所有者
```bash
# 需要 root 权限或 sudo
chown user file.txt              # 修改所有者
chown user:group file.txt        # 同时修改所有者和组
chown :group file.txt            # 只修改组
chown -R user:group mydir/       # 递归修改
```

### 7.3 chgrp — 修改所属组
```bash
chgrp group file.txt
chgrp -R group mydir/
```

### 7.4 umask — 默认权限
```bash
umask                   # 查看当前 umask（通常是 022）
umask 027               # 设置 umask

# 文件默认权限 = 666 - umask = 666 - 022 = 644 (rw-r--r--)
# 目录默认权限 = 777 - umask = 777 - 022 = 755 (rwxr-xr-x)
```

---

## 八、用户管理基础

### 8.1 查看用户信息
```bash
whoami                  # 当前用户名
id                      # 当前用户的 UID、GID、所属组
id username             # 查看指定用户
groups                  # 当前用户所属的组
who                     # 当前登录的用户
w                       # 登录用户及其活动
```

### 8.2 用户管理（需要 root）
```bash
# 创建用户
sudo useradd -m username          # -m 创建家目录
sudo useradd -m -s /bin/bash username  # 指定 shell

# 设置密码
sudo passwd username

# 删除用户
sudo userdel username              # 保留家目录
sudo userdel -r username           # 删除家目录

# 修改用户
sudo usermod -aG groupname username  # 添加到附加组（-a 保留原有组）
```

### 8.3 sudo 与 su
```bash
sudo command            # 以 root 身份执行一条命令
sudo -i                 # 切换到 root shell
su username             # 切换到其他用户
su - username           # 切换用户并加载环境变量
```

---

## 九、管道与重定向

### 9.1 重定向
```bash
# 输出重定向
echo "hello" > file.txt          # 覆盖写入
echo "world" >> file.txt         # 追加写入
ls /nonexist 2> error.log        # 错误输出重定向
ls /nonexist 2>> error.log       # 错误输出追加
command > output.txt 2>&1        # 标准输出和错误输出合并重定向
command &> output.txt            # 同上（简写）

# 输入重定向
sort < file.txt                  # 从文件读取输入
wc -l < file.txt                 # 统计文件行数

# /dev/null 黑洞（丢弃输出）
command > /dev/null 2>&1         # 丢弃所有输出
```

### 9.2 管道（|）
将前一个命令的输出作为后一个命令的输入：

```bash
# 基础管道
ls -l | head -5                  # 只看前5行
cat file.txt | sort | uniq       # 排序去重
ps aux | grep python             # 找 python 进程

# 常用管道组合
cat access.log | grep "404" | wc -l          # 统计404次数
cat data.csv | sort -t',' -k2 -n | tail -5   # CSV按第2列排序取最后5行
ls -lS | head -11                             # 当前目录最大的10个文件
du -sh * | sort -rh | head -10               # 各目录大小排名
history | grep "git" | tail -20              # 最近的git命令
```

### 9.3 xargs
将标准输入转为命令参数：

```bash
find . -name "*.tmp" | xargs rm         # 删除找到的文件
find . -name "*.py" | xargs grep "TODO" # 在找到的文件中搜索
echo "file1 file2 file3" | xargs touch  # 创建多个文件
```

---

## 十、其他常用命令

### 10.1 压缩与解压
```bash
# tar
tar -czf archive.tar.gz mydir/        # 压缩目录为 .tar.gz
tar -xzf archive.tar.gz               # 解压 .tar.gz
tar -xzf archive.tar.gz -C /tmp/      # 解压到指定目录
tar -tf archive.tar.gz                 # 查看压缩包内容

# zip
zip -r archive.zip mydir/             # 压缩为 zip
unzip archive.zip                     # 解压 zip
unzip archive.zip -d /tmp/            # 解压到指定目录
```

### 10.2 磁盘与内存
```bash
df -h                  # 磁盘使用情况（人类可读）
du -sh mydir/          # 目录总大小
du -sh *               # 当前目录下各项大小
free -h                # 内存使用情况
```

### 10.3 进程管理
```bash
ps aux                 # 查看所有进程
ps aux | grep python   # 找 python 进程
top                    # 实时进程监控（q退出）
htop                   # 更好的进程监控（需安装）

kill PID               # 终止进程
kill -9 PID            # 强制终止
killall python         # 终止所有 python 进程

# 后台运行
command &              # 后台运行
nohup command &        # 后台运行，退出终端不中断
jobs                   # 查看后台任务
fg %1                  # 将后台任务1拉到前台
```

### 10.4 网络
```bash
ping google.com             # 测试连通性
curl https://example.com    # 发送 HTTP 请求
wget https://example.com/file.zip  # 下载文件
ifconfig                    # 查看网络接口（或 ip addr）
netstat -tlnp               # 查看监听端口（或 ss -tlnp）
```

---

## 速查表

| 分类 | 命令 | 用途 |
|------|------|------|
| 目录 | `cd`, `ls`, `pwd`, `mkdir`, `rmdir` | 导航和管理目录 |
| 文件 | `touch`, `cp`, `mv`, `rm`, `ln` | 创建、复制、移动、删除 |
| 查看 | `cat`, `less`, `head`, `tail`, `wc` | 查看文件内容 |
| 搜索 | `find`, `grep`, `which` | 查找文件和内容 |
| 权限 | `chmod`, `chown`, `chgrp` | 管理权限 |
| 用户 | `whoami`, `id`, `sudo`, `su` | 用户管理 |
| 管道 | `\|`, `>`, `>>`, `2>`, `xargs` | 重定向和管道 |
| 压缩 | `tar`, `zip`, `unzip` | 压缩解压 |
| 进程 | `ps`, `top`, `kill`, `bg`, `fg` | 进程管理 |
| 磁盘 | `df`, `du`, `free` | 空间查看 |
