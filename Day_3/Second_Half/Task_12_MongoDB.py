# FDE Week 3 - Day 3
# Task 12: MongoDB Operations

import json
from pathlib import Path
from pymongo import MongoClient

report = []


def show(title, data=None):
    message = title

    if data is not None:
        message += "\n" + json.dumps(data, indent=4)

    print(message)
    report.append(message)


with MongoClient(
    "mongodb://127.0.0.1:27017",
    serverSelectionTimeoutMS=5000
) as client:

    client.admin.command("ping")
    show("MongoDB connection successful")

    db = client["fde_week3_mongo"]

    employees = db["employees"]
    departments = db["departments"]

    # Reset only our sample training documents
    employees.delete_many({
        "_id": {"$in": [1, 2, 3, 4, 5]}
    })

    departments.delete_many({
        "_id": {"$in": ["IT", "HR", "Sales"]}
    })

    # Insert department documents
    departments.insert_many([
        {"_id": "IT", "name": "Information Technology"},
        {"_id": "HR", "name": "Human Resources"},
        {"_id": "Sales", "name": "Sales"}
    ])

    # Insert employee using insert_one
    employees.insert_one({
        "_id": 1,
        "name": "Arun",
        "department_id": "IT",
        "salary": 60000
    })

    # Insert employees using insert_many
    employees.insert_many([
        {
            "_id": 2,
            "name": "Divya",
            "department_id": "IT",
            "salary": 75000
        },
        {
            "_id": 3,
            "name": "Priya",
            "department_id": "HR",
            "salary": 45000
        },
        {
            "_id": 4,
            "name": "Anitha",
            "department_id": "HR",
            "salary": 48000
        },
        {
            "_id": 5,
            "name": "Meena",
            "department_id": "Sales",
            "salary": 52000
        }
    ])

    show("\nTotal employees:", employees.count_documents({}))

    # Query 1: Find IT employees
    it_employees = list(
        employees.find(
            {"department_id": "IT"},
            {"_id": 0}
        ).sort("name", 1)
    )

    show("\nIT Employees:", it_employees)

    # Query 2: Update salary
    result = employees.update_one(
        {"_id": 1},
        {"$set": {"salary": 65000}}
    )

    show("\nModified documents:", result.modified_count)

    show(
        "Updated employee:",
        employees.find_one({"_id": 1}, {"_id": 0})
    )

    # Query 3: Average salary per department
    pipeline = [
        {
            "$match": {
                "salary": {"$gt": 0}
            }
        },
        {
            "$group": {
                "_id": "$department_id",
                "average_salary": {"$avg": "$salary"}
            }
        },
        {"$sort": {"_id": 1}}
    ]

    show(
        "\nAverage Salary by Department:",
        list(employees.aggregate(pipeline))
    )

    # Query 4: Join department information
    lookup_pipeline = [
        {
            "$lookup": {
                "from": "departments",
                "localField": "department_id",
                "foreignField": "_id",
                "as": "department_info"
            }
        },
        {"$unwind": "$department_info"},
        {
            "$project": {
                "_id": 0,
                "name": 1,
                "salary": 1,
                "department": "$department_info.name"
            }
        },
        {"$sort": {"name": 1}}
    ]

    show(
        "\nEmployees with Department Names:",
        list(employees.aggregate(lookup_pipeline))
    )


# Save actual results
root = Path(__file__).resolve().parents[2]

output = root / "reports" / "Day_3" / "12_mongodb.txt"

output.parent.mkdir(parents=True, exist_ok=True)
output.write_text("\n".join(report), encoding="utf-8")

print(f"\nResults saved to: {output}")