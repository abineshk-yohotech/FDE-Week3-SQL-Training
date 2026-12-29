# FDE Week 3 – PostgreSQL Training

## Overview

PostgreSQL practice tasks completed as part of the Forward Deployed Engineer (FDE) training programme.

## Technologies Used

- PostgreSQL 19
- Python
- psycopg2
- Visual Studio Code
- Git and GitHub

## Day 1 – SQL Fundamentals

| Task | Topic |
|---|---|
| Task 01 | Filtering, Sorting and Pagination |
| Task 02 | Aggregations and GROUP BY |
| Task 03 | SQL Joins |
| Task 04 | Common Table Expressions and Subqueries |

## Day 2 – Advanced SQL

| Task | Topic |
|---|---|
| Task 05 | Window Functions |
| Task 06 | JSONB Queries and GIN Indexes |
| Task 07 | Table Constraints and Data Validation |
| Task 08 | Indexes, Query Performance and Safe Queries |

## Performance Analysis

| Experiment | Execution Time |
|---|---:|
| Before indexing | 14.087 ms |
| After indexing | 0.469 ms |
| Selecting all columns | 592.594 ms |
| Selecting two columns | 78.487 ms |

The customer ID index achieved approximately a 30x improvement in execution time on the sample dataset containing 200,000 records. Results may vary across executions and environments.

## Parameterized Queries

- Normal customer query: 20 matching records.
- Unsafe query demonstration: 200,000 matching records.
- Safe integer query: invalid input rejected.
- Safe parameterized text comparison: zero matching records.

## Execution Instructions

1. Install PostgreSQL and the PostgreSQL extension in VS Code.
2. Create a dedicated database named `fde_week3_sql`.
3. Execute the SQL scripts sequentially from Task 01 to Task 08.
4. Install the Python dependency using `requirements.txt`.
5. Execute `Task_08_Safe_Queries.py` and enter the local database password when prompted.

## Results

Actual query results, constraint validation errors and performance measurements are available in the `reports` directory.

All eight tasks and four bonus challenges have been completed.