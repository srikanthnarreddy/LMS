"""Run after migrations: `uv run python seed_customers.py`
Inserts sample customers. Safe to re-run: rows whose mobile_no already exists are skipped.
"""
from datetime import date

from app.db.session import SessionLocal
from app.models.customer import Customer

# (cust_name, mobile_no, cust_profession, cust_salary_range, cust_created_date)
SAMPLE_CUSTOMERS = [
    ("Rahul Sharma", 9876543210, "Software Engineer", 1200000, date(2026, 1, 15)),
    ("Ananya Iyer", 9123456780, "Doctor", 2400000, date(2026, 2, 3)),
    ("Vikram Singh", 9988776655, "Business Owner", 3500000, date(2026, 3, 22)),
    ("Sneha Patel", 9012345678, "Teacher", 600000, date(2026, 4, 10)),
    ("Karthik Reddy", 9345678901, "Chartered Accountant", 1800000, date(2026, 5, 5)),
    ("Meera Joshi", 9567890123, "Architect", 1500000, date(2026, 6, 18)),
    ("Arjun Das", 9789012345, "Student", 0, date(2026, 7, 1)),
    ("Fatima Khan", 9890123456, "Nurse", 700000, date(2026, 8, 27)),
    ("Rohan Gupta", 9654321098, "Sales Manager", 1100000, date(2026, 9, 9)),
    ("Divya Menon", 9432109876, "Lawyer", 2000000, date(2026, 10, 14)),
]


def run() -> None:
    db = SessionLocal()
    try:
        created = 0
        for name, mobile, profession, salary, created_date in SAMPLE_CUSTOMERS:
            if db.query(Customer).filter(Customer.mobile_no == mobile).first():
                continue
            db.add(Customer(
                cust_name=name, mobile_no=mobile, cust_profession=profession,
                cust_salary_range=salary, cust_created_date=created_date,
            ))
            created += 1
        db.commit()
        print(f"Seeded {created} new customer(s).")
    finally:
        db.close()


if __name__ == "__main__":
    run()
