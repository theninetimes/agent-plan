# 4.29 今日学习：SQL约束、事务

## 学习目标
1. 掌握各种约束的用法
2. 理解主键与外键的关系
3. 掌握多表查询（JOIN）
4. 掌握分组查询（GROUP BY）与子查询
5. 理解事务的概念与 ACID 特性
6. 掌握事务的使用

---

## 一、约束（Constraints）

约束是对表中数据的规则限制，保证数据的正确性和完整性。

### 1.1 约束类型总览

| 约束 | 关键字 | 作用 |
|------|--------|------|
| 主键 | PRIMARY KEY | 唯一标识每行，非空且唯一 |
| 自增 | AUTO_INCREMENT | 自动递增（配合主键） |
| 非空 | NOT NULL | 不允许为 NULL |
| 唯一 | UNIQUE | 值不能重复（允许NULL） |
| 默认 | DEFAULT | 未指定时使用默认值 |
| 检查 | CHECK | 限制值的范围 |
| 外键 | FOREIGN KEY | 关联其他表的主键 |

### 1.2 建表时定义约束
```sql
CREATE TABLE employees (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '员工ID',
    name VARCHAR(50) NOT NULL COMMENT '姓名',
    email VARCHAR(100) UNIQUE COMMENT '邮箱',
    age INT CHECK (age >= 18 AND age <= 65) COMMENT '年龄',
    gender CHAR(1) DEFAULT 'M' COMMENT '性别',
    dept_id INT COMMENT '部门ID',

    -- 外键约束
    CONSTRAINT fk_dept FOREIGN KEY (dept_id)
        REFERENCES departments(id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);
```

### 1.3 主键（PRIMARY KEY）
```sql
-- 单列主键
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50)
);

-- 联合主键
CREATE TABLE order_items (
    order_id INT,
    product_id INT,
    quantity INT,
    PRIMARY KEY (order_id, product_id)
);
```

### 1.4 唯一约束（UNIQUE）
```sql
-- 单列唯一
CREATE TABLE users (
    id INT PRIMARY KEY,
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(20) UNIQUE
);

-- 联合唯一（两列组合不重复）
CREATE TABLE course_student (
    student_id INT,
    course_id INT,
    UNIQUE (student_id, course_id)
);
```

### 1.5 检查约束（CHECK）
```sql
CREATE TABLE products (
    id INT PRIMARY KEY,
    name VARCHAR(100),
    price DECIMAL(10,2) CHECK (price > 0),
    stock INT CHECK (stock >= 0),
    status CHAR(1) CHECK (status IN ('A', 'B', 'C'))
);
```

### 1.6 添加和删除约束
```sql
-- 添加约束
ALTER TABLE employees ADD UNIQUE (email);
ALTER TABLE employees ADD CHECK (age >= 18);
ALTER TABLE employees ADD CONSTRAINT fk_dept
    FOREIGN KEY (dept_id) REFERENCES departments(id);

-- 删除约束
ALTER TABLE employees DROP INDEX email;        -- 删除唯一约束
ALTER TABLE employees DROP CHECK chk_name;     -- 删除检查约束
ALTER TABLE employees DROP FOREIGN KEY fk_dept; -- 删除外键
```

---

## 二、外键（FOREIGN KEY）

### 2.1 外键的作用
外键确保表之间的引用完整性：子表的外键值必须在父表中存在。

```
departments（父表）          employees（子表）
+----+--------+             +----+------+---------+
| id | name   |             | id | name | dept_id |
+----+--------+             +----+------+---------+
|  1 | 技术部 |  ←────────  |  1 | 张三 |    1    |
|  2 | 市场部 |  ←────────  |  2 | 李四 |    2    |
|  3 | 管理部 |             |  3 | 王五 |    1    |
+----+--------+             +----+------+---------+
```

### 2.2 外键行为

| 行为 | ON DELETE | ON UPDATE |
|------|-----------|-----------|
| RESTRICT | 阻止删除父记录（默认） | 阻止更新 |
| CASCADE | 级联删除子记录 | 级联更新子记录 |
| SET NULL | 子记录外键设为 NULL | 设为 NULL |
| SET DEFAULT | 设为默认值 | 设为默认值 |

```sql
-- 示例：删除部门时，员工的 dept_id 设为 NULL
CREATE TABLE employees (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50),
    dept_id INT,
    FOREIGN KEY (dept_id) REFERENCES departments(id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);
```

---

## 三、多表查询（JOIN）

### 3.1 准备数据
```sql
CREATE TABLE departments (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL
);

CREATE TABLE employees (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    salary DECIMAL(10,2),
    dept_id INT,
    FOREIGN KEY (dept_id) REFERENCES departments(id)
);

INSERT INTO departments VALUES (1,'技术部'), (2,'市场部'), (3,'管理部'), (4,'财务部');
INSERT INTO employees VALUES
    (1,'张三',15000,1), (2,'李四',12000,2), (3,'王五',18000,1),
    (4,'赵六',25000,3), (5,'钱七',10000,2), (6,'孙八',20000,NULL);
-- 孙八没有部门，财务部没有员工
```

### 3.2 内连接（INNER JOIN）
只返回两表中匹配的行。

```sql
-- 标准写法
SELECT e.name, e.salary, d.name AS department
FROM employees e
INNER JOIN departments d ON e.dept_id = d.id;

-- 结果：5行（孙八没有部门所以不显示）
-- 张三  15000  技术部
-- 李四  12000  市场部
-- 王五  18000  技术部
-- 赵六  25000  管理部
-- 钱七  10000  市场部

-- 隐式写法（不推荐，但要能看懂）
SELECT e.name, d.name
FROM employees e, departments d
WHERE e.dept_id = d.id;
```

### 3.3 左连接（LEFT JOIN）
返回左表所有行，右表没匹配的填 NULL。

```sql
SELECT e.name, e.salary, d.name AS department
FROM employees e
LEFT JOIN departments d ON e.dept_id = d.id;

-- 结果：6行（孙八也显示，部门为NULL）
-- 张三  15000  技术部
-- ...
-- 孙八  20000  NULL
```

### 3.4 右连接（RIGHT JOIN）
返回右表所有行，左表没匹配的填 NULL。

```sql
SELECT e.name, d.name AS department
FROM employees e
RIGHT JOIN departments d ON e.dept_id = d.id;

-- 结果：财务部也显示，员工为NULL
-- ...
-- NULL  财务部
```

### 3.5 全连接
MySQL 不直接支持 FULL JOIN，用 UNION 实现：

```sql
SELECT e.name, d.name AS department
FROM employees e LEFT JOIN departments d ON e.dept_id = d.id
UNION
SELECT e.name, d.name AS department
FROM employees e RIGHT JOIN departments d ON e.dept_id = d.id;
```

### 3.6 自连接
表与自己连接，常用于层级结构。

```sql
-- 查找每个员工的上级
CREATE TABLE staff (
    id INT PRIMARY KEY,
    name VARCHAR(50),
    manager_id INT
);

INSERT INTO staff VALUES (1,'老板',NULL), (2,'张三',1), (3,'李四',1), (4,'王五',2);

SELECT s.name AS 员工, m.name AS 上级
FROM staff s
LEFT JOIN staff m ON s.manager_id = m.id;
-- 老板  NULL
-- 张三  老板
-- 李四  老板
-- 王五  张三
```

### 3.7 多表连接
```sql
-- 三表连接
SELECT e.name, d.name AS dept, p.name AS project
FROM employees e
JOIN departments d ON e.dept_id = d.id
JOIN projects p ON e.project_id = p.id;
```

---

## 四、分组查询（GROUP BY）

### 4.1 基本分组
```sql
-- 每个部门的人数和平均薪资
SELECT dept_id, COUNT(*) AS 人数, AVG(salary) AS 平均薪资
FROM employees
GROUP BY dept_id;

-- 配合 JOIN 显示部门名
SELECT d.name, COUNT(*) AS 人数, AVG(e.salary) AS 平均薪资
FROM employees e
JOIN departments d ON e.dept_id = d.id
GROUP BY d.name;
```

### 4.2 HAVING（分组后筛选）
```sql
-- WHERE 在分组前筛选，HAVING 在分组后筛选

-- 平均薪资 > 15000 的部门
SELECT d.name, AVG(e.salary) AS avg_salary
FROM employees e
JOIN departments d ON e.dept_id = d.id
GROUP BY d.name
HAVING avg_salary > 15000;

-- 人数 >= 2 的部门
SELECT dept_id, COUNT(*) AS cnt
FROM employees
GROUP BY dept_id
HAVING cnt >= 2;
```

### 4.3 WHERE vs HAVING

| 对比 | WHERE | HAVING |
|------|-------|--------|
| 执行时机 | 分组前 | 分组后 |
| 能否用聚合函数 | 不能 | 能 |
| 过滤对象 | 原始行 | 分组结果 |

```sql
-- 先过滤薪资>10000的人，再按部门分组，再筛选平均薪资>15000的部门
SELECT dept_id, AVG(salary) AS avg_sal
FROM employees
WHERE salary > 10000         -- 先过滤行
GROUP BY dept_id             -- 再分组
HAVING avg_sal > 15000       -- 再过滤组
ORDER BY avg_sal DESC;       -- 最后排序
```

---

## 五、子查询

### 5.1 标量子查询（返回一个值）
```sql
-- 查询薪资高于平均薪资的员工
SELECT * FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees);

-- 查询最高薪资的员工
SELECT * FROM employees
WHERE salary = (SELECT MAX(salary) FROM employees);
```

### 5.2 列子查询（返回一列）
```sql
-- 查询技术部和市场部的员工
SELECT * FROM employees
WHERE dept_id IN (
    SELECT id FROM departments WHERE name IN ('技术部', '市场部')
);

-- 查询薪资高于所有市场部员工的人
SELECT * FROM employees
WHERE salary > ALL (
    SELECT salary FROM employees WHERE dept_id = 2
);

-- 查询薪资高于任意市场部员工的人
SELECT * FROM employees
WHERE salary > ANY (
    SELECT salary FROM employees WHERE dept_id = 2
);
```

### 5.3 行子查询（返回一行）
```sql
-- 查询与张三同部门同薪资的员工
SELECT * FROM employees
WHERE (dept_id, salary) = (
    SELECT dept_id, salary FROM employees WHERE name = '张三'
);
```

### 5.4 表子查询（返回多行多列）
```sql
-- 查询每个部门薪资最高的员工
SELECT * FROM employees
WHERE (dept_id, salary) IN (
    SELECT dept_id, MAX(salary)
    FROM employees
    GROUP BY dept_id
);

-- 子查询作为临时表
SELECT dept_name, avg_salary
FROM (
    SELECT d.name AS dept_name, AVG(e.salary) AS avg_salary
    FROM employees e
    JOIN departments d ON e.dept_id = d.id
    GROUP BY d.name
) AS dept_stats
WHERE avg_salary > 15000;
```

### 5.5 EXISTS
```sql
-- 查询有员工的部门
SELECT * FROM departments d
WHERE EXISTS (
    SELECT 1 FROM employees e WHERE e.dept_id = d.id
);

-- 查询没有员工的部门
SELECT * FROM departments d
WHERE NOT EXISTS (
    SELECT 1 FROM employees e WHERE e.dept_id = d.id
);
```

---

## 六、事务（Transaction）

### 6.1 什么是事务
事务是一组 SQL 操作的逻辑单元，要么**全部成功**，要么**全部失败回滚**。

经典案例：银行转账
```
张三账户 -1000 元
李四账户 +1000 元
→ 这两步必须同时成功或同时失败
```

### 6.2 ACID 特性

| 特性 | 英文 | 含义 |
|------|------|------|
| 原子性 | Atomicity | 事务中的操作要么全做，要么全不做 |
| 一致性 | Consistency | 事务前后数据保持一致（如转账总额不变） |
| 隔离性 | Isolation | 多个事务并发时互不干扰 |
| 持久性 | Durability | 事务提交后数据永久保存 |

### 6.3 事务操作
```sql
-- 开启事务
START TRANSACTION;
-- 或
BEGIN;

-- 执行 SQL
UPDATE accounts SET balance = balance - 1000 WHERE name = '张三';
UPDATE accounts SET balance = balance + 1000 WHERE name = '李四';

-- 提交（确认所有操作）
COMMIT;

-- 或回滚（撤销所有操作）
ROLLBACK;
```

### 6.4 完整示例
```sql
-- 创建账户表
CREATE TABLE accounts (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50),
    balance DECIMAL(10, 2)
);
INSERT INTO accounts VALUES (1, '张三', 5000), (2, '李四', 3000);

-- 转账事务
START TRANSACTION;

-- 检查余额
SELECT balance FROM accounts WHERE name = '张三';
-- 假设余额足够

-- 扣款
UPDATE accounts SET balance = balance - 1000 WHERE name = '张三';

-- 加款
UPDATE accounts SET balance = balance + 1000 WHERE name = '李四';

-- 验证
SELECT * FROM accounts;

-- 确认没问题，提交
COMMIT;

-- 如果中途出错
-- ROLLBACK;
```

### 6.5 自动提交
```sql
-- 查看自动提交状态
SELECT @@autocommit;    -- 1=开启

-- MySQL 默认每条 SQL 自动提交
-- 关闭自动提交后，需要手动 COMMIT
SET autocommit = 0;

-- 执行操作...
UPDATE accounts SET balance = balance - 100 WHERE id = 1;

-- 手动提交
COMMIT;

-- 恢复自动提交
SET autocommit = 1;
```

### 6.6 保存点（SAVEPOINT）
```sql
START TRANSACTION;

INSERT INTO employees VALUES (10, '新员工A', 15000, 1);
SAVEPOINT sp1;

INSERT INTO employees VALUES (11, '新员工B', 16000, 2);
SAVEPOINT sp2;

INSERT INTO employees VALUES (12, '新员工C', 17000, 3);

-- 回滚到 sp2（撤销新员工C）
ROLLBACK TO sp2;

-- 提交（新员工A和B保留）
COMMIT;
```

---

## 七、隔离级别（了解）

| 级别 | 脏读 | 不可重复读 | 幻读 |
|------|------|------------|------|
| READ UNCOMMITTED | 可能 | 可能 | 可能 |
| READ COMMITTED | 不会 | 可能 | 可能 |
| REPEATABLE READ（MySQL默认） | 不会 | 不会 | 可能 |
| SERIALIZABLE | 不会 | 不会 | 不会 |

```sql
-- 查看当前隔离级别
SELECT @@transaction_isolation;

-- 设置隔离级别
SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED;
```

**名词解释：**
- **脏读**：读到其他事务未提交的数据
- **不可重复读**：同一事务内两次读取结果不同（别人UPDATE了）
- **幻读**：同一事务内两次查询行数不同（别人INSERT了）

---

## 速查表

| 操作 | SQL |
|------|-----|
| 主键 | `col INT PRIMARY KEY AUTO_INCREMENT` |
| 非空 | `col VARCHAR(50) NOT NULL` |
| 唯一 | `col VARCHAR(100) UNIQUE` |
| 默认 | `col CHAR(1) DEFAULT 'M'` |
| 检查 | `col INT CHECK (col > 0)` |
| 外键 | `FOREIGN KEY (col) REFERENCES table(col)` |
| 内连接 | `A INNER JOIN B ON A.x = B.x` |
| 左连接 | `A LEFT JOIN B ON A.x = B.x` |
| 分组 | `GROUP BY col HAVING condition` |
| 子查询 | `WHERE col IN (SELECT ...)` |
| 开启事务 | `START TRANSACTION;` |
| 提交 | `COMMIT;` |
| 回滚 | `ROLLBACK;` |
