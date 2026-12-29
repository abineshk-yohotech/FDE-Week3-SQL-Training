-- FDE Week 3 - Day 2
-- Task 08: Indexes and Query Performance

-- Create a large orders table
CREATE TABLE IF NOT EXISTS big_orders (
    id INT PRIMARY KEY,
    customer_id INT,
    amount INT
);

-- Generate 200,000 sample order records
INSERT INTO big_orders (id, customer_id, amount)
SELECT g,
       ((g - 1) % 10000) + 1,
       100 + (g % 5000)
FROM generate_series(1, 200000) AS g
ON CONFLICT (id) DO NOTHING;

-- Verify record count
SELECT COUNT(*) AS total_orders
FROM big_orders;

-- Remove our training index if rerunning the experiment
DROP INDEX IF EXISTS idx_big_orders_customer_id;

ANALYZE big_orders;

-- Query 1: Performance before indexing
SELECT 'BEFORE INDEX' AS experiment;

EXPLAIN (ANALYZE, BUFFERS)
SELECT id, customer_id, amount
FROM big_orders
WHERE customer_id = 1;

-- Create an index on customer_id
CREATE INDEX idx_big_orders_customer_id
ON big_orders (customer_id);

ANALYZE big_orders;

-- Query 2: Performance after indexing
SELECT 'AFTER INDEX' AS experiment;

EXPLAIN (ANALYZE, BUFFERS)
SELECT id, customer_id, amount
FROM big_orders
WHERE customer_id = 1;

-- Verify matching records
SELECT COUNT(*) AS matching_orders
FROM big_orders
WHERE customer_id = 1;

-- Bonus: Compare SELECT * against specific columns

CREATE TEMP TABLE IF NOT EXISTS wide_orders (
    id INT,
    customer_id INT,
    amount INT,
    description TEXT
);

TRUNCATE pg_temp.wide_orders;

INSERT INTO wide_orders
SELECT id, customer_id, amount,
       repeat(md5(id::text), 60)
FROM big_orders
WHERE id <= 10000;

ANALYZE wide_orders;

SELECT 'SELECT ALL COLUMNS' AS experiment;

EXPLAIN (ANALYZE, BUFFERS, SERIALIZE TEXT)
SELECT *
FROM wide_orders;

SELECT 'SELECT TWO COLUMNS' AS experiment;

EXPLAIN (ANALYZE, BUFFERS, SERIALIZE TEXT)
SELECT id, customer_id
FROM wide_orders;