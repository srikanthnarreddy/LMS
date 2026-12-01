"""Run after migrations AND after the other seeds:
    uv run python seed_customers.py
    uv run python seed_roles.py
    uv run python seed_teams.py
    uv run python seed_employees.py
    uv run python seed_ticket_monitoring.py

Inserts sample monitoring entries that follow three cases through their lifecycle.
IDs are looked up by customer mobile, role name, team name and employee mobile,
so the seed works whatever serial values the database assigned.
Safe to re-run: an entry with the same case_id and status is skipped.
"""
import sys
from datetime import date

from app.db.session import SessionLocal
from app.models.customer import Customer
from app.models.employee import Employee
from app.models.role import RoleRecord
from app.models.team import Team
from app.models.ticket_monitoring import TicketMonitoring

# (case_id, customer mobile, role name, team name, handler mobile, status, comments, date)
SAMPLE_ENTRIES = [
    ("TCK-2026-0001", 9876543210, "Associate", "Cards", 9810000005, "New",
     "Card declined abroad. Ticket logged and assigned.", date(2026, 11, 2)),
    ("TCK-2026-0001", 9876543210, "Senior Associate", "Cards", 9810000003, "Under Review",
     "Checked with issuing bank: card blocked by fraud rule.", date(2026, 11, 3)),
    ("TCK-2026-0001", 9876543210, "Manager", "Cards", 9810000001, "Resolved",
     "Fraud block lifted; customer confirmed card works.", date(2026, 11, 4)),
    ("TCK-2026-0002", 9123456780, "Associate", "Loan", 9810000007, "New",
     "Customer wants to prepay home loan; needs foreclosure statement.", date(2026, 11, 10)),
    ("TCK-2026-0002", 9123456780, "Senior Associate", "Loan", 9810000006, "Under Review",
     "Foreclosure statement requested from operations.", date(2026, 11, 11)),
    ("TCK-2026-0003", 9988776655, "Associate", "Loan", 9810000008, "Reassigned",
     "Query is about insurance on the loan; moved to Insurance team.", date(2026, 11, 20)),
]


def _lookup(db, model, column, value, what: str) -> int:
    row = db.query(model).filter(column == value).first()
    if row is None:
        sys.exit(f"Missing {what} '{value}'. Run the other seed files first (see top of this file).")
    return getattr(row, model.__mapper__.primary_key[0].name)


def run() -> None:
    db = SessionLocal()
    try:
        created = 0
        for case_id, cust_mobile, role_name, team_name, handler_mobile, status, comments, day in SAMPLE_ENTRIES:
            exists = db.query(TicketMonitoring).filter(
                TicketMonitoring.case_id == case_id, TicketMonitoring.status == status
            ).first()
            if exists:
                continue
            db.add(TicketMonitoring(
                case_id=case_id,
                customer_id=_lookup(db, Customer, Customer.mobile_no, cust_mobile, "customer with mobile"),
                role_id=_lookup(db, RoleRecord, RoleRecord.role_name, role_name, "role"),
                cust_mobile_no=str(cust_mobile),
                team_id=_lookup(db, Team, Team.team_name, team_name, "team"),
                status=status,
                handler_id=_lookup(db, Employee, Employee.mobile_no, handler_mobile, "employee with mobile"),
                comments=comments,
                date=day,
            ))
            created += 1
        db.commit()
        print(f"Seeded {created} new ticket monitoring entr{'y' if created == 1 else 'ies'}.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
