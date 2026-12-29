# FDE Week 3 - Day 2
# Task 08: Parameterized SQL Queries

from getpass import getpass
from pathlib import Path
from contextlib import closing

import psycopg2


password = getpass("Enter PostgreSQL password: ")
report = []


def show(message):
    print(message)
    report.append(str(message))


with closing(psycopg2.connect(
    host="localhost",
    port=5432,
    database="fde_week3_sql",
    user="postgres",
    password=password
)) as conn:

    # Read-only session for this local training exercise
    conn.set_session(readonly=True, autocommit=True)

    show("PostgreSQL connection successful")

    # Recommended: parameterized query
    def get_orders(customer_id):
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, customer_id, amount
                FROM big_orders
                WHERE customer_id = %s
                ORDER BY id
                """,
                (customer_id,)
            )
            return cursor.fetchall()

    # Test 1: Normal customer ID
    orders = get_orders(1)

    show(f"Normal query matches: {len(orders)}")
    show(f"First three records: {orders[:3]}")

    # Test 2: Intentional unsafe example
    # Fixed sample input, local training database only
    test_input = "1 OR 1=1"

    with conn.cursor() as cursor:
        unsafe_query = (
            f"SELECT COUNT(*) FROM big_orders "
            f"WHERE customer_id = {test_input}"
        )

        cursor.execute(unsafe_query)
        unsafe_count = cursor.fetchone()[0]

    show(f"Unsafe query matches: {unsafe_count}")

    # Test 3: Same input using parameter binding
    try:
        safe_orders = get_orders(test_input)
        show(f"Safe query matches: {len(safe_orders)}")

    except psycopg2.errors.InvalidTextRepresentation:
        show("Safe integer query: Invalid input rejected")

    # Demonstrate that the bound input remains literal text
    with conn.cursor() as cursor:
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM big_orders
            WHERE customer_id::text = %s
            """,
            (test_input,)
        )
        safe_count = cursor.fetchone()[0]

    show(f"Safe text comparison matches: {safe_count}")

    show("Conclusion: Always use parameterized queries.")


# Save actual execution results
root = Path(__file__).resolve().parents[2]
output = root / "reports" / "Day_2" / "08_safe_queries.txt"

output.parent.mkdir(parents=True, exist_ok=True)
output.write_text("\n".join(report), encoding="utf-8")

print(f"Results saved to: {output}")