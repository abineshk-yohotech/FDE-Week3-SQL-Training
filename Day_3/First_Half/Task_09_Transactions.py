# FDE Week 3 - Day 3
# Task 09: Bank Transfer Transactions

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

    # Create and initialize accounts
    with conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS accounts (
                    id INT PRIMARY KEY,
                    name TEXT NOT NULL,
                    balance INT CHECK (balance >= 0)
                )
            """)

            cursor.execute("""
                INSERT INTO accounts (id, name, balance)
                VALUES
                    (1, 'Arun', 10000),
                    (2, 'Priya', 5000)
                ON CONFLICT (id)
                DO UPDATE SET
                    name = EXCLUDED.name,
                    balance = EXCLUDED.balance
            """)

    def show_balances(title):
        show(title)

        with conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT name, balance
                    FROM accounts
                    ORDER BY id
                """)

                for name, balance in cursor.fetchall():
                    show(f"{name}: {balance}")

    def transfer(from_id, to_id, amount,
                 simulate_failure=False):

        if amount <= 0 or from_id == to_id:
            raise ValueError("Invalid transfer")

        # Transaction context manager
        with conn:
            with conn.cursor() as cursor:

                cursor.execute("""
                    SELECT id, balance
                    FROM accounts
                    WHERE id IN (%s, %s)
                    ORDER BY id
                    FOR UPDATE
                """, (from_id, to_id))

                balances = dict(cursor.fetchall())

                if len(balances) != 2:
                    raise ValueError("Account not found")

                if balances[from_id] < amount:
                    raise ValueError("Insufficient balance")

                # Debit sender
                cursor.execute("""
                    UPDATE accounts
                    SET balance = balance - %s
                    WHERE id = %s
                """, (amount, from_id))

                # Simulate transaction failure
                if simulate_failure:
                    raise RuntimeError(
                        "Simulated failure after debit"
                    )

                # Credit receiver
                cursor.execute("""
                    UPDATE accounts
                    SET balance = balance + %s
                    WHERE id = %s
                """, (amount, to_id))

    # Test 1: Initial balances
    show_balances("Initial balances:")

    # Test 2: Successful transfer
    transfer(1, 2, 2000)
    show_balances("\nAfter successful transfer:")

    # Test 3: Rollback
    try:
        transfer(1, 2, 1000, simulate_failure=True)
    except RuntimeError:
        show("\nSimulated failure - transaction rolled back")

    show_balances("Balances after rollback:")

    # Test 4: Insufficient balance
    try:
        transfer(1, 2, 9000)
    except ValueError as error:
        show(f"\nTransfer rejected: {error}")

    show_balances("Final balances:")


# Save results
root = Path(__file__).resolve().parents[2]
output = root / "reports" / "Day_3" / "09_transactions.txt"

output.parent.mkdir(parents=True, exist_ok=True)
output.write_text("\n".join(report), encoding="utf-8")

print(f"\nResults saved to: {output}")