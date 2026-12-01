"""Run after migrations: `uv run python seed_roles.py`
Inserts sample roles. Safe to re-run: roles whose name already exists are skipped.
Run before seed_employees.py, which looks roles up by name.
"""
from app.db.session import SessionLocal
from app.models.role import RoleRecord

SAMPLE_ROLES = [
    "Manager",
    "Senior Associate",
    "Associate",
    "Team Lead",
    "Executive",
    "Intern",
]


def run() -> None:
    db = SessionLocal()
    try:
        created = 0
        for role_name in SAMPLE_ROLES:
            if db.query(RoleRecord).filter(RoleRecord.role_name == role_name).first():
                continue
            db.add(RoleRecord(role_name=role_name))
            db.flush()  # keeps role_id order the same as the list
            created += 1
        db.commit()
        print(f"Seeded {created} new role(s).")
    finally:
        db.close()


if __name__ == "__main__":
    run()
