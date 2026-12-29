-- FDE Week 3 - Day 1
-- Task 04: Common Table Expressions

-- Query 1: Calculate total order amount per customer
WITH customer_totals AS (
    SELECT c.id AS customer_id,
           c.name,
           SUM(o.amount) AS total_amount
    FROM customers AS c
    INNER JOIN orders AS o
    ON c.id = o.customer_id
    GROUP BY c.id, c.name
)
SELECT name, total_amount
FROM customer_totals
ORDER BY customer_id;

-- Query 2: Customers with total spending above 500
WITH customer_totals AS (
    SELECT c.id AS customer_id,
           c.name,
           SUM(o.amount) AS total_amount
    FROM customers AS c
    INNER JOIN orders AS o
    ON c.id = o.customer_id
    GROUP BY c.id, c.name
)
SELECT name, total_amount
FROM customer_totals
WHERE total_amount > 500
ORDER BY customer_id;

-- Query 3: Combine two CTEs
WITH customer_totals AS (
    SELECT c.id AS customer_id,
           c.name,
           SUM(o.amount) AS total_amount
    FROM customers AS c
    INNER JOIN orders AS o
    ON c.id = o.customer_id
    GROUP BY c.id, c.name
),
order_counts AS (
    SELECT customer_id,
           COUNT(id) AS order_count
    FROM orders
    GROUP BY customer_id
)
SELECT ct.name,
       ct.total_amount,
       oc.order_count
FROM customer_totals AS ct
INNER JOIN order_counts AS oc
ON ct.customer_id = oc.customer_id
ORDER BY ct.customer_id;

-- Bonus: Solve Query 2 using a subquery instead
SELECT name, total_amount
FROM (
    SELECT c.id AS customer_id,
           c.name,
           SUM(o.amount) AS total_amount
    FROM customers AS c
    INNER JOIN orders AS o
    ON c.id = o.customer_id
    GROUP BY c.id, c.name
) AS customer_totals
WHERE total_amount > 500
ORDER BY customer_id;

-- Both approaches return the same result.
-- CTEs improve readability by separating
-- intermediate calculations from the final query.