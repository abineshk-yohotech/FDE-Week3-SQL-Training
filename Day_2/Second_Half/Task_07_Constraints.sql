-- FDE Week 3 - Day 2
-- Task 07: Table Constraints

CREATE TABLE IF NOT EXISTS orders_v2 (
    id INT PRIMARY KEY,
    order_number TEXT UNIQUE,
    customer_email TEXT NOT NULL,
    amount INT CHECK (amount > 0),
    customer_id INT REFERENCES customers(id)
);

-- Temporary table to capture actual PostgreSQL errors
CREATE TEMP TABLE IF NOT EXISTS constraint_errors (
    test_id INT,
    violated_constraint TEXT,
    error_code TEXT,
    error_message TEXT
);

TRUNCATE pg_temp.constraint_errors;

-- Test invalid records and capture violations

DO $$
BEGIN

    -- Test 1: NOT NULL violation
    BEGIN
        INSERT INTO orders_v2
        VALUES (9001, 'TEST-001', NULL, 500, 1);

        RAISE EXCEPTION 'Expected NOT NULL violation';
    EXCEPTION WHEN not_null_violation THEN
        INSERT INTO constraint_errors
        VALUES (1, 'NOT NULL', SQLSTATE, SQLERRM);
    END;

    -- Test 2: CHECK violation
    BEGIN
        INSERT INTO orders_v2
        VALUES (9002, 'TEST-002', 'demo@example.test', -500, 1);

        RAISE EXCEPTION 'Expected CHECK violation';
    EXCEPTION WHEN check_violation THEN
        INSERT INTO constraint_errors
        VALUES (2, 'CHECK', SQLSTATE, SQLERRM);
    END;

    -- Test 3: FOREIGN KEY violation
    BEGIN
        INSERT INTO orders_v2
        VALUES (9003, 'TEST-003', 'demo@example.test', 500, 999);

        RAISE EXCEPTION 'Expected FOREIGN KEY violation';
    EXCEPTION WHEN foreign_key_violation THEN
        INSERT INTO constraint_errors
        VALUES (3, 'FOREIGN KEY', SQLSTATE, SQLERRM);
    END;

    -- Test 4: UNIQUE violation
    BEGIN
        INSERT INTO orders_v2 VALUES
            (9004, 'TEST-DUP', 'demo1@example.test', 500, 1),
            (9005, 'TEST-DUP', 'demo2@example.test', 700, 2);

        RAISE EXCEPTION 'Expected UNIQUE violation';
    EXCEPTION WHEN unique_violation THEN
        INSERT INTO constraint_errors
        VALUES (4, 'UNIQUE', SQLSTATE, SQLERRM);
    END;

    -- Additional test: PRIMARY KEY violation
    BEGIN
        INSERT INTO orders_v2 VALUES
            (9006, 'TEST-PK1', 'demo1@example.test', 500, 1),
            (9006, 'TEST-PK2', 'demo2@example.test', 700, 2);

        RAISE EXCEPTION 'Expected PRIMARY KEY violation';
    EXCEPTION WHEN unique_violation THEN
        INSERT INTO constraint_errors
        VALUES (5, 'PRIMARY KEY', SQLSTATE, SQLERRM);
    END;

END $$;

-- Display actual constraint error messages
SELECT violated_constraint, error_code, error_message
FROM constraint_errors
ORDER BY test_id;

-- Insert three valid records
INSERT INTO orders_v2 VALUES
    (201, 'ORD-201', 'arun@example.test', 1200, 1),
    (202, 'ORD-202', 'priya@example.test', 800, 2),
    (203, 'ORD-203', 'rahul@example.test', 1500, 3)
ON CONFLICT (id) DO NOTHING;

-- Verify valid records
SELECT id, order_number, customer_email,
       amount, customer_id
FROM orders_v2
ORDER BY id;

-- Database constraints protect data regardless of
-- which application inserts it, unlike checks
-- performed only in Python.