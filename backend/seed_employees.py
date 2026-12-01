"""Run after migrations and after seed_teams.py and seed_roles.py:
    uv run python seed_teams.py
    uv run python seed_roles.py
    uv run python seed_employees.py

Inserts sample employees. Safe to re-run: rows whose mobile_no already exists are skipped.
Team, role and manager are looked up by team name, role name and manager mobile,
so the seed doesn't depend on serial values. Managers are listed before their reports.
"""
import sys
from datetime import date

from app.db.session import SessionLocal
from app.models.employee import Employee
from app.models.role import RoleRecord
from app.models.team import Team

# (team name, emp_name, role name, emp_doj, mobile_no, manager_mobile, emp_relieving)
SAMPLE_EMPLOYEES = [
    ("Cards", "Sameer Kulkarni", "Manager", date(2020, 4, 1), 9810000001, None, 0),
    ("Loan", "Nisha Verma", "Manager", date(2021, 6, 15), 9810000002, None, 0),
    ("Cards", "Arjun Mehta", "Senior Associate", date(2022, 1, 10), 9810000003, 9810000001, 0),
    ("Cards", "Kavya Pillai", "Senior Associate", date(2023, 3, 20), 9810000004, 9810000001, 0),
    ("Cards", "Ravi Shankar", "Associate", date(2024, 7, 8), 9810000005, 9810000001, 0),
    ("Loan", "Leela Rao", "Senior Associate", date(2022, 9, 5), 9810000006, 9810000002, 0),
    ("Loan", "Imran Sheikh", "Associate", date(2023, 11, 13), 9810000007, 9810000002, 0),
    ("Loan", "Pooja Nair", "Associate", date(2025, 2, 3), 9810000008, 9810000002, 1),
]


def _require(row, what: str, value, seed_file: str):
    if row is None:
        sys.exit(f"Missing {what} '{value}'. Run `uv run python {seed_file}` first.")
    return row


def run() -> None:
    db = SessionLocal()
    try:
        created = 0
        for team_name, name, role_name, doj, mobile, manager_mobile, relieving in SAMPLE_EMPLOYEES:
            if db.query(Employee).filter(Employee.mobile_no == mobile).first():
                continue
            team = _require(db.query(Team).filter(Team.team_name == team_name).first(),
                            "team", team_name, "seed_teams.py")
            role = _require(db.query(RoleRecord).filter(RoleRecord.role_name == role_name).first(),
                            "role", role_name, "seed_roles.py")
            manager_id = None
            if manager_mobile is not None:
                manager = db.query(Employee).filter(Employee.mobile_no == manager_mobile).first()
                manager_id = manager.emp_id if manager else None
            db.add(Employee(
                team_id=team.team_id, emp_name=name, emp_role=role.role_id, emp_doj=doj,
                mobile_no=mobile, emp_manager=manager_id, emp_relieving=relieving,
            ))
            db.flush()  # assigns emp_id so later rows can reference this one as manager
            created += 1
        db.commit()
        print(f"Seeded {created} new employee(s).")
    finally:
        db.close()


if __name__ == "__main__":
    run()
