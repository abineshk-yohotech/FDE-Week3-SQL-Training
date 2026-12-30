-- FDE Week 3 - Day 3
-- Task 12: Vector Similarity Search

CREATE EXTENSION IF NOT EXISTS vector;

SELECT extversion
FROM pg_extension
WHERE extname = 'vector';

CREATE TABLE IF NOT EXISTS day3_vector_items (
    id INT PRIMARY KEY,
    name TEXT NOT NULL,
    embedding vector(3) NOT NULL
);

INSERT INTO day3_vector_items (id, name, embedding)
VALUES
    (1, 'Item A', '[1,2,3]'),
    (2, 'Item B', '[2,3,4]'),
    (3, 'Item C', '[1,2,2]'),
    (4, 'Item D', '[4,5,6]')
ON CONFLICT (id) DO NOTHING;

-- Calculate Euclidean distance
SELECT name, embedding,
       ROUND(
           (embedding <-> '[1,2,3]'::vector)::numeric,
           4
       ) AS distance
FROM day3_vector_items
ORDER BY embedding <-> '[1,2,3]'::vector;

-- Find nearest vector
SELECT name, embedding,
       embedding <-> '[1,2,3]'::vector AS distance
FROM day3_vector_items
ORDER BY distance
LIMIT 1;