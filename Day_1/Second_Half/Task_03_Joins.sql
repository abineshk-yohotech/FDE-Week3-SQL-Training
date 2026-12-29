-- FDE Week 3 - Day 1
-- Task 03: SQL Joins

CREATE TABLE IF NOT EXISTS customers (
    id INT PRIMARY KEY,
    name TEXT
);

CREATE TABLE IF NOT EXISTS orders (
    id INT PRIMARY KEY,
    customer_id INT,
    amount INT
);

INSERT INTO customers (id, name)
VALUES
    (1, 'Arun'),
    (2, 'Priya'),
    (3, 'Rahul'),
    (4, 'Divya')
ON CONFLICT (id) DO NOTHING;

INSERT INTO orders (id, customer_id, amount)
VALUES
    (101, 1, 500),
    (102, 1, 700),
    (103, 2, 300),
    (104, 5, 900)
ON CONFLICT (id) DO NOTHING;

-- Query 1: INNER JOIN
SELECT c.name, o.id AS order_id, o.amount
FROM customers AS c
INNER JOIN orders AS o
ON c.id = o.customer_id
ORDER BY o.id;

-- Query 2: LEFT JOIN
SELECT c.name, o.id AS order_id, o.amount
FROM customers AS c
LEFT JOIN orders AS o
ON c.id = o.customer_id
ORDER BY c.id, o.id;

-- Query 3: FULL OUTER JOIN
SELECT c.name, o.id AS order_id,
       o.customer_id, o.amount
FROM customers AS c
FULL OUTER JOIN orders AS o
ON c.id = o.customer_id
ORDER BY o.id NULLS LAST, c.id;

-- Query 4: Customers who never placed an order
SELECT c.name
FROM customers AS c
LEFT JOIN orders AS o
ON c.id = o.customer_id
WHERE o.id IS NULL
ORDER BY c.id;

-- Additional practice: RIGHT JOIN
SELECT c.name, o.id AS order_id, o.amount
FROM customers AS c
RIGHT JOIN orders AS o
ON c.id = o.customer_id
ORDER BY o.id;