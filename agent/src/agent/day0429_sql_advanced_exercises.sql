-- 4.29 SQL约束、事务 练习题
-- 在 MySQL 中逐步执行以下语句

-- ==========================================
-- 练习1：约束练习
-- ==========================================

CREATE DATABASE IF NOT EXISTS advanced_db
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE advanced_db;

-- 1. 创建带完整约束的表
CREATE TABLE departments (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL UNIQUE,
    budget DECIMAL(12, 2) CHECK (budget >= 0)
);

CREATE TABLE employees (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    age INT CHECK (age >= 18 AND age <= 65),
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(20) UNIQUE,
    dept_id INT,
    salary DECIMAL(10, 2) NOT NULL CHECK (salary > 0),
    status CHAR(1) DEFAULT 'A' CHECK (status IN ('A', 'I', 'L')),
    hire_date DATE NOT NULL,
    FOREIGN KEY (dept_id) REFERENCES departments(id)
        ON DELETE SET NULL ON UPDATE CASCADE
);

-- 2. 插入测试数据
INSERT INTO departments (name, budget) VALUES
    ('技术部', 500000), ('市场部', 300000), ('管理部', 200000);

INSERT INTO employees (name, age, email, phone, dept_id, salary, hire_date) VALUES
    ('张三', 25, 'zs@test.com', '13800001111', 1, 15000, '2024-01-15'),
    ('李四', 30, 'ls@test.com', '13800002222', 2, 12000, '2023-06-01'),
    ('王五', 28, 'ww@test.com', '13800003333', 1, 18000, '2023-09-01'),
    ('赵六', 35, 'zl@test.com', '13800004444', 3, 25000, '2020-03-15'),
    ('钱七', 22, 'qq@test.com', '13800005555', 2, 10000, '2024-07-01');

-- 3. 测试约束（以下语句预期会报错）

-- 测试 NOT NULL：姓名不能为空
-- INSERT INTO employees (name, age, salary, hire_date) VALUES (NULL, 25, 10000, '2024-01-01');

-- 测试 UNIQUE：邮箱不能重复
-- INSERT INTO employees (name, age, email, salary, hire_date) VALUES ('测试', 25, 'zs@test.com', 10000, '2024-01-01');

-- 测试 CHECK：年龄不能小于18
-- INSERT INTO employees (name, age, salary, hire_date) VALUES ('测试', 16, 10000, '2024-01-01');

-- 测试 CHECK：薪资不能为负
-- INSERT INTO employees (name, age, salary, hire_date) VALUES ('测试', 25, -100, '2024-01-01');

-- 测试外键：部门ID必须存在
-- INSERT INTO employees (name, age, salary, hire_date, dept_id) VALUES ('测试', 25, 10000, '2024-01-01', 99);

-- 4. 测试外键行为
-- 删除技术部，观察员工的 dept_id 变为 NULL
-- DELETE FROM departments WHERE id = 1;
-- SELECT * FROM employees;


-- ==========================================
-- 练习2：多表查询（JOIN）
-- ==========================================

-- 重新准备数据
DROP TABLE IF EXISTS employees;
DROP TABLE IF EXISTS departments;
DROP TABLE IF EXISTS projects;

CREATE TABLE departments (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL
);

CREATE TABLE employees (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    salary DECIMAL(10, 2),
    dept_id INT,
    manager_id INT,
    FOREIGN KEY (dept_id) REFERENCES departments(id)
);

CREATE TABLE projects (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    dept_id INT,
    budget DECIMAL(12, 2),
    FOREIGN KEY (dept_id) REFERENCES departments(id)
);

INSERT INTO departments VALUES (1,'技术部'), (2,'市场部'), (3,'管理部'), (4,'财务部');

INSERT INTO employees VALUES
    (1, '老板', 50000, 3, NULL),
    (2, '张三', 15000, 1, 1),
    (3, '李四', 12000, 2, 1),
    (4, '王五', 18000, 1, 2),
    (5, '赵六', 25000, 3, 1),
    (6, '钱七', 10000, 2, 3),
    (7, '孙八', 20000, 1, 2),
    (8, '周九', 16000, NULL, NULL);

INSERT INTO projects VALUES
    (1, '电商平台', 1, 100000),
    (2, '品牌推广', 2, 50000),
    (3, '内部管理系统', 1, 80000),
    (4, '年度审计', 4, 30000);

-- 1. 内连接：查询每个员工及其部门名
SELECT e.name AS 员工, e.salary, d.name AS 部门
FROM employees e
INNER JOIN departments d ON e.dept_id = d.id;

-- 2. 左连接：显示所有员工（包括没有部门的）
SELECT e.name AS 员工, IFNULL(d.name, '未分配') AS 部门
FROM employees e
LEFT JOIN departments d ON e.dept_id = d.id;

-- 3. 右连接：显示所有部门（包括没有员工的）
SELECT d.name AS 部门, IFNULL(e.name, '暂无') AS 员工
FROM employees e
RIGHT JOIN departments d ON e.dept_id = d.id;

-- 4. 自连接：查询每个员工的上级
SELECT e.name AS 员工, IFNULL(m.name, '无上级') AS 上级
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.id;

-- 5. 多表连接：员工 + 部门 + 该部门的项目
SELECT e.name AS 员工, d.name AS 部门, p.name AS 项目, p.budget AS 预算
FROM employees e
JOIN departments d ON e.dept_id = d.id
JOIN projects p ON d.id = p.dept_id
ORDER BY d.name;


-- ==========================================
-- 练习3：分组查询与 HAVING
-- ==========================================

-- 1. 每个部门的人数、平均薪资、最高薪资
SELECT d.name AS 部门,
    COUNT(*) AS 人数,
    ROUND(AVG(e.salary), 0) AS 平均薪资,
    MAX(e.salary) AS 最高薪资
FROM employees e
JOIN departments d ON e.dept_id = d.id
GROUP BY d.name;

-- 2. 平均薪资 > 15000 的部门
SELECT d.name AS 部门, ROUND(AVG(e.salary), 0) AS 平均薪资
FROM employees e
JOIN departments d ON e.dept_id = d.id
GROUP BY d.name
HAVING 平均薪资 > 15000;

-- 3. 人数 >= 2 且平均薪资 > 12000 的部门
SELECT d.name AS 部门,
    COUNT(*) AS 人数,
    ROUND(AVG(e.salary), 0) AS 平均薪资
FROM employees e
JOIN departments d ON e.dept_id = d.id
GROUP BY d.name
HAVING 人数 >= 2 AND 平均薪资 > 12000;

-- 4. 先筛选薪资>10000的人，再按部门分组统计
SELECT d.name AS 部门, COUNT(*) AS 高薪人数, ROUND(AVG(e.salary), 0) AS 平均薪资
FROM employees e
JOIN departments d ON e.dept_id = d.id
WHERE e.salary > 10000
GROUP BY d.name
ORDER BY 平均薪资 DESC;


-- ==========================================
-- 练习4：子查询
-- ==========================================

-- 1. 薪资高于平均薪资的员工
SELECT name, salary
FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees)
ORDER BY salary DESC;

-- 2. 查询技术部的所有员工（用子查询）
SELECT * FROM employees
WHERE dept_id = (SELECT id FROM departments WHERE name = '技术部');

-- 3. 查询每个部门薪资最高的员工
SELECT e.name, e.salary, d.name AS 部门
FROM employees e
JOIN departments d ON e.dept_id = d.id
WHERE e.salary = (
    SELECT MAX(salary) FROM employees WHERE dept_id = e.dept_id
);

-- 4. 查询有员工的部门
SELECT * FROM departments
WHERE id IN (SELECT DISTINCT dept_id FROM employees WHERE dept_id IS NOT NULL);

-- 5. 查询没有员工的部门（用 NOT EXISTS）
SELECT * FROM departments d
WHERE NOT EXISTS (
    SELECT 1 FROM employees e WHERE e.dept_id = d.id
);

-- 6. 查询薪资高于所在部门平均薪资的员工
SELECT e.name, e.salary, d.name AS 部门, dept_avg.avg_sal AS 部门平均
FROM employees e
JOIN departments d ON e.dept_id = d.id
JOIN (
    SELECT dept_id, ROUND(AVG(salary), 0) AS avg_sal
    FROM employees
    WHERE dept_id IS NOT NULL
    GROUP BY dept_id
) dept_avg ON e.dept_id = dept_avg.dept_id
WHERE e.salary > dept_avg.avg_sal;


-- ==========================================
-- 练习5：事务
-- ==========================================

-- 创建账户表
CREATE TABLE accounts (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    balance DECIMAL(10, 2) NOT NULL CHECK (balance >= 0)
);

INSERT INTO accounts VALUES (1, '张三', 5000), (2, '李四', 3000);
SELECT * FROM accounts;

-- 1. 正常转账（张三转1000给李四）
START TRANSACTION;
UPDATE accounts SET balance = balance - 1000 WHERE name = '张三';
UPDATE accounts SET balance = balance + 1000 WHERE name = '李四';
-- 检查结果
SELECT * FROM accounts;
COMMIT;
SELECT '转账成功' AS 状态;
SELECT * FROM accounts;

-- 2. 转账失败回滚（张三余额不足）
START TRANSACTION;
-- 先检查余额
SELECT balance FROM accounts WHERE name = '张三';
-- 假设要转10000，余额不足
-- 执行扣款（会因 CHECK 约束失败或业务逻辑判断）
-- UPDATE accounts SET balance = balance - 10000 WHERE name = '张三';
ROLLBACK;
SELECT '转账已回滚' AS 状态;
SELECT * FROM accounts;

-- 3. 保存点练习
START TRANSACTION;

INSERT INTO employees (name, salary, dept_id) VALUES ('新员工A', 15000, 1);
SAVEPOINT sp1;

INSERT INTO employees (name, salary, dept_id) VALUES ('新员工B', 16000, 2);
SAVEPOINT sp2;

INSERT INTO employees (name, salary, dept_id) VALUES ('新员工C', 17000, 3);

-- 回滚到 sp2（撤销新员工C的插入）
ROLLBACK TO sp2;

-- 提交（新员工A和B保留）
COMMIT;

-- 验证
SELECT * FROM employees WHERE name LIKE '新员工%';


-- ==========================================
-- 练习6：综合实战 - 电商数据库
-- ==========================================

-- 创建表
CREATE TABLE customers (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    city VARCHAR(50)
);

CREATE TABLE orders (
    id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT NOT NULL,
    order_date DATE NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL CHECK (total_amount > 0),
    status ENUM('pending', 'shipped', 'delivered', 'cancelled') DEFAULT 'pending',
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);

INSERT INTO customers VALUES
    (1, '张三', '北京'), (2, '李四', '上海'),
    (3, '王五', '广州'), (4, '赵六', '北京'), (5, '钱七', '深圳');

INSERT INTO orders (customer_id, order_date, total_amount, status) VALUES
    (1, '2026-01-15', 299.00, 'delivered'),
    (1, '2026-02-20', 1599.00, 'delivered'),
    (2, '2026-01-10', 499.00, 'delivered'),
    (2, '2026-03-05', 89.00, 'shipped'),
    (3, '2026-02-28', 2999.00, 'delivered'),
    (3, '2026-04-01', 199.00, 'pending'),
    (4, '2026-03-15', 599.00, 'cancelled'),
    (1, '2026-04-10', 799.00, 'shipped');

-- 1. 每位客户的订单数和总消费
SELECT c.name AS 客户, c.city AS 城市,
    COUNT(o.id) AS 订单数,
    COALESCE(SUM(o.total_amount), 0) AS 总消费
FROM customers c
LEFT JOIN orders o ON c.id = o.customer_id
GROUP BY c.id, c.name, c.city
ORDER BY 总消费 DESC;

-- 2. 消费最高的客户
SELECT c.name, SUM(o.total_amount) AS total
FROM customers c
JOIN orders o ON c.id = o.customer_id
GROUP BY c.id, c.name
ORDER BY total DESC
LIMIT 1;

-- 3. 各城市的订单统计
SELECT c.city AS 城市,
    COUNT(o.id) AS 订单数,
    ROUND(AVG(o.total_amount), 2) AS 平均订单金额,
    SUM(o.total_amount) AS 总金额
FROM customers c
JOIN orders o ON c.id = o.customer_id
GROUP BY c.city
ORDER BY 总金额 DESC;

-- 4. 各订单状态统计
SELECT status AS 状态, COUNT(*) AS 数量, SUM(total_amount) AS 金额
FROM orders
GROUP BY status;

-- 5. 没有下过单的客户
SELECT c.name
FROM customers c
LEFT JOIN orders o ON c.id = o.customer_id
WHERE o.id IS NULL;

-- 6. 消费高于平均消费的客户
SELECT c.name, SUM(o.total_amount) AS total
FROM customers c
JOIN orders o ON c.id = o.customer_id
GROUP BY c.id, c.name
HAVING total > (
    SELECT AVG(customer_total) FROM (
        SELECT SUM(total_amount) AS customer_total
        FROM orders
        GROUP BY customer_id
    ) AS t
)
ORDER BY total DESC;


-- ==========================================
-- 清理
-- ==========================================
-- DROP DATABASE advanced_db;
-- 取消上面的注释来清理练习数据
