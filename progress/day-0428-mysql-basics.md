# 4.28 今日学习：MySQL基础、库表创建、基础SQL

## 学习目标
1. 理解关系型数据库的基本概念
2. 掌握 MySQL 安装与连接
3. 掌握数据库和表的创建与管理
4. 掌握数据类型的选择
5. 熟练使用增删改查（CRUD）
6. 掌握条件查询与排序

---

## 一、数据库基本概念

### 1.1 什么是关系型数据库
- 数据以**表（Table）**的形式存储
- 表由**行（Row/Record）**和**列（Column/Field）**组成
- 表之间可以通过**外键**建立关系

```
数据库（Database）
├── 表1：employees
│   ├── 行1：张三, 25, 技术部
│   ├── 行2：李四, 30, 市场部
│   └── ...
├── 表2：departments
│   ├── 行1：技术部, 3楼
│   └── ...
└── 表3：...
```

### 1.2 常见关系型数据库

| 数据库 | 特点 |
|--------|------|
| MySQL | 开源免费，最流行，Web开发首选 |
| PostgreSQL | 功能强大，复杂查询性能好 |
| SQLite | 轻量级，嵌入式，无需服务器 |
| Oracle | 企业级，商业收费 |
| SQL Server | 微软出品，.NET 生态 |

---

## 二、MySQL 安装与连接

### 2.1 安装
```bash
# macOS
brew install mysql
brew services start mysql      # 启动服务

# Ubuntu
sudo apt install mysql-server
sudo systemctl start mysql

# 设置 root 密码
mysql_secure_installation
```

### 2.2 连接
```bash
# 命令行连接
mysql -u root -p               # 输入密码后进入

# 指定主机和端口
mysql -h 127.0.0.1 -P 3306 -u root -p

# 退出
exit;
# 或
quit;
```

### 2.3 基本规则
- SQL 语句以**分号**结尾
- SQL **不区分大小写**（关键字建议大写，表名列名小写）
- 注释：`-- 单行注释` 或 `/* 多行注释 */`

---

## 三、数据库操作

```sql
-- 查看所有数据库
SHOW DATABASES;

-- 创建数据库
CREATE DATABASE mydb;
CREATE DATABASE IF NOT EXISTS mydb;
CREATE DATABASE mydb CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 使用数据库
USE mydb;

-- 查看当前数据库
SELECT DATABASE();

-- 删除数据库
DROP DATABASE mydb;
DROP DATABASE IF EXISTS mydb;

-- 查看建库语句
SHOW CREATE DATABASE mydb;
```

---

## 四、数据类型

### 4.1 数值类型

| 类型 | 大小 | 范围 | 用途 |
|------|------|------|------|
| TINYINT | 1字节 | -128~127 | 状态、标志 |
| INT | 4字节 | ±21亿 | 常用整数 |
| BIGINT | 8字节 | 很大 | ID、大数值 |
| FLOAT | 4字节 | 约7位精度 | 近似小数 |
| DOUBLE | 8字节 | 约15位精度 | 近似小数 |
| DECIMAL(M,D) | 变长 | 精确 | 金额（如 DECIMAL(10,2)） |

### 4.2 字符串类型

| 类型 | 最大长度 | 用途 |
|------|----------|------|
| CHAR(n) | 255 | 固定长度（如性别、状态码） |
| VARCHAR(n) | 65535 | 可变长度（如姓名、邮箱） |
| TEXT | 65535 | 长文本（如文章内容） |
| LONGTEXT | 4GB | 超长文本 |

**CHAR vs VARCHAR：**
- CHAR(10) 存 "abc" 占 10 字节（补空格）
- VARCHAR(10) 存 "abc" 占 4 字节（3+1长度标记）
- 固定长度用 CHAR，可变长度用 VARCHAR

### 4.3 日期时间类型

| 类型 | 格式 | 用途 |
|------|------|------|
| DATE | YYYY-MM-DD | 日期 |
| TIME | HH:MM:SS | 时间 |
| DATETIME | YYYY-MM-DD HH:MM:SS | 日期时间 |
| TIMESTAMP | YYYY-MM-DD HH:MM:SS | 时间戳（自动更新） |
| YEAR | YYYY | 年份 |

---

## 五、表操作

### 5.1 创建表
```sql
CREATE TABLE employees (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    age INT,
    gender CHAR(1) DEFAULT 'M',
    department VARCHAR(50),
    salary DECIMAL(10, 2),
    hire_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 约束说明：
-- PRIMARY KEY    主键，唯一且非空
-- AUTO_INCREMENT 自增（通常配合主键）
-- NOT NULL       非空
-- DEFAULT        默认值
-- UNIQUE         唯一
```

### 5.2 查看表
```sql
-- 查看所有表
SHOW TABLES;

-- 查看表结构
DESC employees;
-- 或
DESCRIBE employees;
-- 或
SHOW COLUMNS FROM employees;

-- 查看建表语句
SHOW CREATE TABLE employees;
```

### 5.3 修改表
```sql
-- 添加列
ALTER TABLE employees ADD email VARCHAR(100);
ALTER TABLE employees ADD phone VARCHAR(20) AFTER name;  -- 指定位置

-- 修改列类型
ALTER TABLE employees MODIFY salary DECIMAL(12, 2);

-- 修改列名和类型
ALTER TABLE employees CHANGE gender sex CHAR(1);

-- 删除列
ALTER TABLE employees DROP email;

-- 重命名表
ALTER TABLE employees RENAME TO staff;
-- 或
RENAME TABLE employees TO staff;
```

### 5.4 删除表
```sql
DROP TABLE employees;
DROP TABLE IF EXISTS employees;

-- 清空数据但保留表结构
TRUNCATE TABLE employees;
```

---

## 六、插入数据（INSERT）

```sql
-- 插入单行（指定列）
INSERT INTO employees (name, age, gender, department, salary, hire_date)
VALUES ('张三', 25, 'M', '技术部', 15000.00, '2024-01-15');

-- 插入单行（全部列，按顺序）
INSERT INTO employees
VALUES (NULL, '李四', 30, 'M', '市场部', 12000.00, '2023-06-01', NOW());

-- 插入多行
INSERT INTO employees (name, age, gender, department, salary, hire_date) VALUES
    ('王五', 28, 'M', '技术部', 18000.00, '2023-09-01'),
    ('赵六', 35, 'F', '管理部', 25000.00, '2020-03-15'),
    ('钱七', 22, 'F', '市场部', 10000.00, '2024-07-01');
```

---

## 七、查询数据（SELECT）

### 7.1 基本查询
```sql
-- 查询所有列
SELECT * FROM employees;

-- 查询指定列
SELECT name, salary FROM employees;

-- 别名
SELECT name AS 姓名, salary AS 薪资 FROM employees;

-- 去重
SELECT DISTINCT department FROM employees;

-- 计算列
SELECT name, salary, salary * 12 AS annual_salary FROM employees;
```

### 7.2 条件查询（WHERE）
```sql
-- 比较
SELECT * FROM employees WHERE age > 25;
SELECT * FROM employees WHERE department = '技术部';
SELECT * FROM employees WHERE salary >= 15000;
SELECT * FROM employees WHERE name != '张三';

-- 逻辑运算
SELECT * FROM employees WHERE age > 25 AND salary > 15000;
SELECT * FROM employees WHERE department = '技术部' OR department = '市场部';
SELECT * FROM employees WHERE NOT department = '管理部';

-- 范围
SELECT * FROM employees WHERE age BETWEEN 25 AND 30;
SELECT * FROM employees WHERE salary NOT BETWEEN 10000 AND 15000;

-- 列表匹配
SELECT * FROM employees WHERE department IN ('技术部', '市场部');
SELECT * FROM employees WHERE age IN (25, 28, 30);

-- NULL 判断
SELECT * FROM employees WHERE email IS NULL;
SELECT * FROM employees WHERE email IS NOT NULL;

-- 模糊查询
SELECT * FROM employees WHERE name LIKE '张%';    -- 以张开头
SELECT * FROM employees WHERE name LIKE '%三';    -- 以三结尾
SELECT * FROM employees WHERE name LIKE '%五%';   -- 包含五
SELECT * FROM employees WHERE name LIKE '张_';    -- 张+一个字符
```

### 7.3 排序（ORDER BY）
```sql
-- 升序（默认）
SELECT * FROM employees ORDER BY salary;
SELECT * FROM employees ORDER BY salary ASC;

-- 降序
SELECT * FROM employees ORDER BY salary DESC;

-- 多列排序
SELECT * FROM employees ORDER BY department ASC, salary DESC;

-- 别名排序
SELECT name, salary * 12 AS annual FROM employees ORDER BY annual DESC;
```

### 7.4 限制结果（LIMIT）
```sql
-- 前5条
SELECT * FROM employees LIMIT 5;

-- 跳过3条取5条（分页）
SELECT * FROM employees LIMIT 5 OFFSET 3;
-- 或
SELECT * FROM employees LIMIT 3, 5;  -- LIMIT 偏移, 数量

-- 薪资最高的3人
SELECT * FROM employees ORDER BY salary DESC LIMIT 3;
```

---

## 八、更新数据（UPDATE）

```sql
-- 更新单个字段
UPDATE employees SET salary = 16000 WHERE name = '张三';

-- 更新多个字段
UPDATE employees SET salary = 20000, department = '管理部' WHERE id = 1;

-- 基于计算更新
UPDATE employees SET salary = salary * 1.1 WHERE department = '技术部';

-- ⚠️ 不加 WHERE 会更新所有行！
UPDATE employees SET salary = 0;  -- 危险！所有人薪资变0
```

---

## 九、删除数据（DELETE）

```sql
-- 删除指定行
DELETE FROM employees WHERE name = '张三';
DELETE FROM employees WHERE id = 5;

-- 删除满足条件的行
DELETE FROM employees WHERE salary < 10000;

-- ⚠️ 不加 WHERE 删除所有数据！
DELETE FROM employees;  -- 危险！清空表数据

-- 清空表（更快，重置自增ID）
TRUNCATE TABLE employees;
```

---

## 十、常用函数

### 10.1 聚合函数
```sql
SELECT COUNT(*) FROM employees;                     -- 总行数
SELECT COUNT(email) FROM employees;                  -- 非NULL的email数
SELECT SUM(salary) FROM employees;                   -- 薪资总和
SELECT AVG(salary) FROM employees;                   -- 平均薪资
SELECT MAX(salary) FROM employees;                   -- 最高薪资
SELECT MIN(salary) FROM employees;                   -- 最低薪资

-- 组合使用
SELECT
    COUNT(*) AS 人数,
    AVG(salary) AS 平均薪资,
    MAX(salary) AS 最高薪资,
    MIN(salary) AS 最低薪资,
    SUM(salary) AS 薪资总额
FROM employees;
```

### 10.2 字符串函数
```sql
SELECT CONCAT(name, '-', department) FROM employees;   -- 拼接
SELECT LENGTH(name) FROM employees;                    -- 长度（字节）
SELECT CHAR_LENGTH(name) FROM employees;               -- 长度（字符）
SELECT UPPER(name) FROM employees;                     -- 大写
SELECT LOWER(name) FROM employees;                     -- 小写
SELECT TRIM('  hello  ');                              -- 去空格
SELECT SUBSTRING(name, 1, 1) FROM employees;           -- 截取（从1开始）
SELECT REPLACE(name, '张', '章') FROM employees;       -- 替换
```

### 10.3 日期函数
```sql
SELECT NOW();                          -- 当前日期时间
SELECT CURDATE();                      -- 当前日期
SELECT CURTIME();                      -- 当前时间
SELECT YEAR(hire_date) FROM employees; -- 提取年
SELECT MONTH(hire_date) FROM employees;-- 提取月
SELECT DAY(hire_date) FROM employees;  -- 提取日
SELECT DATEDIFF(NOW(), hire_date) FROM employees;  -- 日期差（天）
SELECT DATE_ADD(hire_date, INTERVAL 1 YEAR) FROM employees;  -- 加1年
```

### 10.4 条件函数
```sql
-- IF
SELECT name, IF(salary > 15000, '高薪', '普通') AS level FROM employees;

-- CASE WHEN
SELECT name, salary,
    CASE
        WHEN salary >= 20000 THEN '高级'
        WHEN salary >= 15000 THEN '中级'
        ELSE '初级'
    END AS level
FROM employees;

-- IFNULL
SELECT name, IFNULL(email, '未填写') FROM employees;
```

---

## 速查表

| 操作 | SQL |
|------|-----|
| 建库 | `CREATE DATABASE db;` |
| 建表 | `CREATE TABLE t (col TYPE, ...);` |
| 插入 | `INSERT INTO t (cols) VALUES (vals);` |
| 查询 | `SELECT cols FROM t WHERE cond ORDER BY col LIMIT n;` |
| 更新 | `UPDATE t SET col=val WHERE cond;` |
| 删除 | `DELETE FROM t WHERE cond;` |
| 改表 | `ALTER TABLE t ADD/MODIFY/DROP col;` |
| 删表 | `DROP TABLE t;` |

### SELECT 执行顺序
```
FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT
```
