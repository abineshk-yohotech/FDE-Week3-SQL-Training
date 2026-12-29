-- FDE Week 3 - Day 1
-- Task 02: Aggregations

-- Query 1: Number of employees in each department
SELECT department, COUNT(id) AS employee_count
FROM employees
GROUP BY department
ORDER BY department;

-- Query 2: Average salary per department
SELECT department,
       ROUND(AVG(salary), 2) AS average_salary
FROM employees
GROUP BY department
ORDER BY department;

-- Query 3: Departments with two or more employees
SELECT department, COUNT(id) AS employee_count
FROM employees
GROUP BY department
HAVING COUNT(id) >= 2
ORDER BY department;

-- Query 4: Departments with average salary above 50000
SELECT department,
       ROUND(AVG(salary), 2) AS average_salary
FROM employees
GROUP BY department
HAVING AVG(salary) > 50000
ORDER BY department;

-- Query 5: Overall salary statistics
SELECT SUM(salary) AS total_salary,
       MAX(salary) AS highest_salary,
       MIN(salary) AS lowest_salary
FROM employees;

-- Bonus: Department with the highest total salary
SELECT department, SUM(salary) AS total_salary
FROM employees
GROUP BY department
ORDER BY total_salary DESC, department
LIMIT 1;