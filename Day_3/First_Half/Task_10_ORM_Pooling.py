# FDE Week 3 - Day 3
# Task 10: SQLAlchemy ORM and Connection Pooling

import logging
from getpass import getpass
from pathlib import Path

from sqlalchemy import (
    create_engine, Column, Integer, String,
    ForeignKey, MetaData, select, text
)
from sqlalchemy.engine import URL
from sqlalchemy.orm import (
    declarative_base, relationship, sessionmaker
)

root = Path(__file__).resolve().parents[2]
reports = root / "reports" / "Day_3"
reports.mkdir(parents=True, exist_ok=True)

password = getpass("Enter PostgreSQL password: ")

# Database connection
database_url = URL.create(
    drivername="postgresql+psycopg2",
    username="postgres",
    password=password,
    host="localhost",
    port=5432,
    database="fde_week3_sql"
)

# Connection pooling and SQL logging
engine = create_engine(
    database_url,
    pool_size=5,
    max_overflow=2,
    echo=True,
    hide_parameters=True
)

# Save generated SQL for the bonus challenge
logger = logging.getLogger("sqlalchemy.engine.Engine")

handler = logging.FileHandler(
    reports / "10_generated_sql.txt",
    mode="w",
    encoding="utf-8"
)

logger.addHandler(handler)

# Separate schema to protect previous training tables
with engine.begin() as connection:
    connection.execute(
        text("CREATE SCHEMA IF NOT EXISTS day3_orm")
    )

Base = declarative_base(
    metadata=MetaData(schema="day3_orm")
)


# Customer model
class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)

    orders = relationship(
        "Order",
        back_populates="customer",
        order_by="Order.id"
    )


# Order model
class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True)

    customer_id = Column(
        Integer,
        ForeignKey("day3_orm.customers.id"),
        nullable=False
    )

    amount = Column(Integer, nullable=False)

    customer = relationship(
        "Customer",
        back_populates="orders"
    )


# Create tables
Base.metadata.create_all(engine)

SessionLocal = sessionmaker(bind=engine)

report = []


def show(message):
    print(message)
    report.append(str(message))


# Insert sample customers and orders
with SessionLocal() as session:

    sample_data = [
        (1, "Arun", [(101, 1200), (102, 800)]),
        (2, "Priya", [(103, 1500), (104, 600)]),
        (3, "Rahul", [(105, 900), (106, 1100)])
    ]

    for customer_id, name, order_data in sample_data:

        if session.get(Customer, customer_id) is None:

            customer = Customer(
                id=customer_id,
                name=name
            )

            for order_id, amount in order_data:
                customer.orders.append(
                    Order(id=order_id, amount=amount)
                )

            session.add(customer)

    session.commit()


# One session per request
def get_customer_orders(customer_id):

    with SessionLocal() as session:

        customer = session.get(Customer, customer_id)

        if customer is None:
            return []

        return [
            (order.id, order.amount)
            for order in customer.orders
        ]


# Display customer order counts
with SessionLocal() as session:

    customers = session.scalars(
        select(Customer).order_by(Customer.id)
    ).all()

    show("\nCustomer Order Counts:")

    for customer in customers:
        show(f"{customer.name}: {len(customer.orders)} orders")


# Retrieve orders using ORM relationship
show("\nArun's Orders:")

for order_id, amount in get_customer_orders(1):
    show(f"Order {order_id}: {amount}")


show("\nConnection Pool Configuration:")
show("Pool size: 5")
show("Maximum overflow: 2")
show("Maximum simultaneous connections: 7")
show(engine.pool.status())

show("\nOne session per request demonstrated.")
show("SQL generated using echo=True.")

# Save results
(reports / "10_orm_pooling.txt").write_text(
    "\n".join(report),
    encoding="utf-8"
)

engine.dispose()
logger.removeHandler(handler)
handler.close()

print("\nResults and generated SQL saved.")