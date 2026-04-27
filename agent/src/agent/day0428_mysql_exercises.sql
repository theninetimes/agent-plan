-- 4.28 MySQL基础、库表创建、基础SQL 练习题
-- 在 MySQL 中逐步执行以下语句

-- ==========================================
-- 练习1：数据库与表的创建
-- ==========================================

-- 1. 创建数据库
CREATE DATABASE IF NOT EXISTS practice_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE practice_db;

-- 2. 创建部门表
CREATE TABLE departments (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL UNIQUE,
    location VARCHAR(100) DEFAULT '总部'
);

-- 3. 创建员工表
CREATE TABLE employees (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    age INT,
    gender CHAR(1) DEFAULT 'M',
    email VARCHAR(100) UNIQUE,
    department_id INT,
    salary DECIMAL(10, 2),
    hire_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. 查看表结构
DESC departments;
DESC employees;


-- ==========================================
-- 练习2：插入数据
-- ==========================================

-- 插入部门
INSERT INTO departments (name, location) VALUES
    ('技术部', '3楼'),
    ('市场部', '5楼'),
    ('管理部', '8楼'),
    ('财务部', '6楼');

-- 插入员工
INSERT INTO employees (name, age, gender, email, department_id, salary, hire_date) VALUES
    ('张三', 25, 'M', 'zhangsan@test.com', 1, 15000.00, '2024-01-15'),
    ('李四', 30, 'M', 'lisi@test.com', 2, 12000.00, '2023-06-01'),
    ('王五', 28, 'M', 'wangwu@test.com', 1, 18000.00, '2023-09-01'),
    ('赵六', 35, 'F', 'zhaoliu@test.com', 3, 25000.00, '2020-03-15'),
    ('钱七', 22, 'F', 'qianqi@test.com', 2, 10000.00, '2024-07-01'),
    ('孙八', 32, 'M', 'sunba@test.com', 1, 20000.00, '2022-04-10'),
    ('周九', 27, 'F', 'zhoujiu@test.com', 3, 22000.00, '2021-11-20'),
    ('吴十', 40, 'M', NULL, 4, 28000.00, '2018-01-01'),
    ('郑十一', 24, 'F', 'zheng11@test.com', 1, 13000.00, '2024-09-01'),
    ('冯十二', 29, 'M', NULL, 2, 14000.00, '2023-02-14');

-- 查看插入的数据
SELECT * FROM employees;
SELECT * FROM departments;


-- ==========================================
-- 练习3：基础查询
-- ==========================================

-- 1. 查询所有员工的姓名和薪资
SELECT name, salary FROM employees;

-- 2. 查询所有不同的部门ID
SELECT DISTINCT department_id FROM employees;

-- 3. 查询年薪（薪资*12），并用别名
SELECT name AS 姓名, salary AS 月薪, salary * 12 AS 年薪 FROM employees;

-- 4. 查询薪资大于15000的员工
SELECT * FROM employees WHERE salary > 15000;

-- 5. 查询技术部（department_id=1）的男性员工
SELECT * FROM employees WHERE department_id = 1 AND gender = 'M';

-- 6. 查询年龄在25到30之间的员工
SELECT * FROM employees WHERE age BETWEEN 25 AND 30;

-- 7. 查询姓张或姓王的员工
SELECT * FROM employees WHERE name LIKE '张%' OR name LIKE '王%';

-- 8. 查询没有邮箱的员工
SELECT * FROM employees WHERE email IS NULL;

-- 9. 查询市场部或财务部的员工
SELECT * FROM employees WHERE department_id IN (2, 4);

-- 10. 按薪资降序排列，取前5名
SELECT name, salary FROM employees ORDER BY salary DESC LIMIT 5;


-- ==========================================
-- 练习4：聚合函数与统计
-- ==========================================

-- 1. 统计员工总数
SELECT COUNT(*) AS 总人数 FROM employees;

-- 2. 统计平均薪资、最高薪资、最低薪资
SELECT
    ROUND(AVG(salary), 2) AS 平均薪资,
    MAX(salary) AS 最高薪资,
    MIN(salary) AS 最低薪资,
    SUM(salary) AS 薪资总额
FROM employees;

-- 3. 统计每个部门的人数和平均薪资
SELECT
    department_id,
    COUNT(*) AS 人数,
    ROUND(AVG(salary), 2) AS 平均薪资
FROM employees
GROUP BY department_id;

-- 4. 统计男女人数
SELECT
    gender AS 性别,
    COUNT(*) AS 人数,
    ROUND(AVG(salary), 2) AS 平均薪资
FROM employees
GROUP BY gender;

-- 5. 查询平均薪资 > 16000 的部门
SELECT
    department_id,
    ROUND(AVG(salary), 2) AS avg_salary
FROM employees
GROUP BY department_id
HAVING avg_salary > 16000;

-- 6. 统计有邮箱的员工数
SELECT COUNT(email) AS 有邮箱的人数 FROM employees;


-- ==========================================
-- 练习5：修改与删除
-- ==========================================

-- 1. 给技术部所有人涨薪10%
UPDATE employees SET salary = salary * 1.1 WHERE department_id = 1;
SELECT name, salary FROM employees WHERE department_id = 1;

-- 2. 将冯十二调到技术部
UPDATE employees SET department_id = 1 WHERE name = '冯十二';

-- 3. 给年龄大于35的员工补充邮箱
UPDATE employees SET email = CONCAT(LOWER(name), '@test.com')
WHERE age > 35 AND email IS NULL;

-- 4. 删除薪资最低的员工
DELETE FROM employees
WHERE salary = (SELECT min_sal FROM (SELECT MIN(salary) AS min_sal FROM employees) AS t);

-- 5. 查看最终数据
SELECT * FROM employees ORDER BY department_id, salary DESC;


-- ==========================================
-- 练习6：综合查询
-- ==========================================

-- 1. 薪资排名（使用变量模拟）
SELECT name, salary,
    CASE
        WHEN salary >= 20000 THEN '高级'
        WHEN salary >= 15000 THEN '中级'
        ELSE '初级'
    END AS 等级
FROM employees
ORDER BY salary DESC;

-- 2. 每个部门薪资最高的员工
SELECT e.name, e.salary, e.department_id
FROM employees e
WHERE e.salary = (
    SELECT MAX(salary) FROM employees WHERE department_id = e.department_id
);

-- 3. 高于平均薪资的员工
SELECT name, salary,
    ROUND(salary - (SELECT AVG(salary) FROM employees), 2) AS 高出均值
FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees)
ORDER BY salary DESC;

-- 4. 入职年份统计
SELECT
    YEAR(hire_date) AS 入职年份,
    COUNT(*) AS 人数
FROM employees
GROUP BY YEAR(hire_date)
ORDER BY 入职年份;

-- 5. 使用函数格式化输出
SELECT
    name AS 姓名,
    CONCAT(salary, '元') AS 薪资,
    CONCAT(DATEDIFF(CURDATE(), hire_date), '天') AS 在职天数,
    IF(gender = 'M', '男', '女') AS 性别
FROM employees
ORDER BY DATEDIFF(CURDATE(), hire_date) DESC;


-- ==========================================
-- 清理
-- ==========================================
-- DROP DATABASE practice_db;
-- 取消上面的注释来清理练习数据
