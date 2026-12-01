"""Run once after migrations: `python seed.py`
Creates demo accounts (password demo1234 for all) so the frontend login works end to end.
"""
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.user import User, Role, ProductType

DEMO_USERS = [
    ("priya.exec", "Priya Nair", Role.executive, None),
    ("arjun.cards", "Arjun Mehta", Role.team_member, ProductType.cards),
    ("leela.loan", "Leela Rao", Role.team_member, ProductType.loan),
    ("sameer.mgr", "Sameer Kulkarni", Role.manager, None),
]


def run() -> None:
    db = SessionLocal()
    try:
        created = 0
        for username, full_name, role, team in DEMO_USERS:
            if db.query(User).filter(User.username == username).first():
                continue
            db.add(User(
                username=username, full_name=full_name,
                password_hash=hash_password("demo1234"), role=role, team=team,
            ))
            created += 1
        db.commit()
        print(f"Seeded {created} new demo user(s) (password: demo1234).")
    finally:
        db.close()


if __name__ == "__main__":
    run()
