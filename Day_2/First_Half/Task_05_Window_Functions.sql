-- FDE Week 3 - Day 2
-- Task 05: Window Functions

-- Query 1: Rank employees within each department
SELECT id, name, department, salary,
       ROW_NUMBER() OVER (
           PARTITION BY department
           ORDER BY salary DESC, id
       ) AS department_rank
FROM employees
ORDER BY department, department_rank;

-- Query 2: Previous and next employee salaries
SELECT id, name, salary,
       LAG(salary) OVER (
           ORDER BY id
       ) AS previous_salary,
       LEAD(salary) OVER (
           ORDER BY id
       ) AS next_salary
FROM employees
ORDER BY id;

-- Query 3: Running total of salary
SELECT id, name, salary,
       SUM(salary) OVER (
           ORDER BY id
       ) AS running_total
FROM employees
ORDER BY id;

-- Query 4: Highest-paid employee in each department
WITH ranked_employees AS (
    SELECT name, department, salary,
           ROW_NUMBER() OVER (
               PARTITION BY department
               ORDER BY salary DESC, id
           ) AS department_rank
    FROM employees
)
SELECT department, name, salary
FROM ranked_employees
WHERE department_rank = 1
ORDER BY department;