    -- FDE Week 3 - Day 1
    -- Task 01: Filtering and Sorting


    -- Create the employees table
    CREATE TABLE IF NOT EXISTS employees (
    id INT PRIMARY KEY,
    name TEXT,
    department TEXT,
    salary INT,
    city TEXT
    );

    -- Insert employee records
    INSERT INTO employees (id, name, department, salary, city)
    VALUES
    (1, 'Arun', 'Sales', 30000, 'Chennai'),
    (2, 'Priya', 'HR', 45000, 'Chennai'),
    (3, 'Rahul', 'IT', 60000, 'Bangalore'),
    (4, 'Divya', 'IT', 75000, 'Chennai'),
    (5, 'Karthik', 'Finance', 90000, 'Mumbai'),
    (6, 'Meena', 'Sales', 52000, 'Bangalore'),
    (7, 'Suresh', 'IT', 68000, 'Chennai'),
    (8, 'Anitha', 'HR', 48000, 'Mumbai')
    ON CONFLICT (id) DO NOTHING;

    -- Query 1: Chennai employees ordered by salary
    SELECT name, salary
    FROM employees
    WHERE city = 'Chennai'
    ORDER BY salary DESC;

    -- Query 2: Top three highest-paid employees
    SELECT name, salary * 12 AS annual_salary
    FROM employees
    ORDER BY salary DESC
    LIMIT 3;

    -- Query 3: Page 2 with three employees per page
    SELECT name
    FROM employees
    ORDER BY id
    LIMIT 3 OFFSET 3;
