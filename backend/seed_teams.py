"""Run after migrations: `uv run python seed_teams.py`
Inserts sample teams. Safe to re-run: teams whose name already exists are skipped.

The names match the product teams tickets are routed to.
Run before seed_employees.py, which looks teams up by name.
"""
from app.db.session import SessionLocal
from app.models.team import Team

SAMPLE_TEAMS = [
    "Cards",
    "Loan",
    "Insurance",
    "Real Estate",
]


def run() -> None:
    db = SessionLocal()
    try:
        created = 0
        for team_name in SAMPLE_TEAMS:
            if db.query(Team).filter(Team.team_name == team_name).first():
                continue
            db.add(Team(team_name=team_name))
            db.flush()  # keeps team_id order the same as the list
            created += 1
        db.commit()
        print(f"Seeded {created} new team(s).")
    finally:
        db.close()


if __name__ == "__main__":
    run()
