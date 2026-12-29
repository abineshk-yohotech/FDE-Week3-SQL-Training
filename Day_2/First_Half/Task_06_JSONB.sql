-- FDE Week 3 - Day 2
-- Task 06: JSONB Queries

-- Create products table
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name TEXT UNIQUE,
    details JSONB
);

-- Insert five sample products
INSERT INTO products (name, details)
VALUES
    ('Dell Inspiron',
     '{"brand":"Dell","ram":16,"tags":["laptop","office"]}'),

    ('Lenovo ThinkPad',
     '{"brand":"Lenovo","ram":16,"tags":["laptop","office"]}'),

    ('HP Pavilion',
     '{"brand":"HP","ram":8,"tags":["laptop","student"]}'),

    ('Dell XPS',
     '{"brand":"Dell","ram":32,"tags":["laptop","premium"]}'),

    ('Apple MacBook',
     '{"brand":"Apple","ram":16,"tags":["laptop","premium"]}')

ON CONFLICT (name)
DO UPDATE SET details = EXCLUDED.details;

-- Query 1: Extract the brand from JSONB
SELECT name, details ->> 'brand' AS brand
FROM products
ORDER BY name;

-- Query 2: Find all Dell products
SELECT name, details
FROM products
WHERE details @> '{"brand":"Dell"}'::jsonb
ORDER BY name;

-- Query 3: Expand and count product tags
SELECT t.tag #>> '{}' AS tag,
       COUNT(DISTINCT p.id) AS product_count
FROM products AS p
CROSS JOIN LATERAL
     jsonb_array_elements(p.details -> 'tags') AS t(tag)
GROUP BY t.tag
ORDER BY product_count DESC, tag;

-- Query 4: Upgrade Dell Inspiron RAM from 16 to 32
UPDATE products
SET details = jsonb_set(
    details,
    '{ram}',
    '32'::jsonb
)
WHERE name = 'Dell Inspiron'
RETURNING name, details ->> 'ram' AS updated_ram;

-- Bonus: Create a GIN index
CREATE INDEX IF NOT EXISTS idx_products_details_gin
ON products USING GIN (details);

-- GIN indexes help speed up JSONB containment
-- searches on larger datasets.