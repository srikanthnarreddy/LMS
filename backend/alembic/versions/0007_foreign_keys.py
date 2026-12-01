"""foreign keys from employees and ticket_monitoring to their master tables

Revision ID: 0007_foreign_keys
Revises: 0006_ticket_monitoring
Create Date: 2026-12-01

All keys use ON DELETE RESTRICT: a team, role, customer or employee that is
still referenced cannot be deleted until the referencing rows are changed.
"""
import sqlalchemy as sa

from alembic import op

revision = "0007_foreign_keys"
down_revision = "0006_ticket_monitoring"
branch_labels = None
depends_on = None

# (constraint name, source table, source column, target table, target column)
FOREIGN_KEYS = [
    ("fk_employees_team_id_teams", "employees", "team_id", "teams", "team_id"),
    ("fk_employees_emp_role_roles", "employees", "emp_role", "roles", "role_id"),
    ("fk_ticket_monitoring_customer_id_customers", "ticket_monitoring", "customer_id", "customers", "cust_id"),
    ("fk_ticket_monitoring_role_id_roles", "ticket_monitoring", "role_id", "roles", "role_id"),
    ("fk_ticket_monitoring_team_id_teams", "ticket_monitoring", "team_id", "teams", "team_id"),
    ("fk_ticket_monitoring_handler_id_employees", "ticket_monitoring", "handler_id", "employees", "emp_id"),
]

# Indexes for FK columns that 0003/0006 didn't already index (keeps RESTRICT checks and joins fast).
NEW_INDEXES = [
    ("ix_employees_team_id", "employees", "team_id"),
    ("ix_employees_emp_role", "employees", "emp_role"),
    ("ix_ticket_monitoring_role_id", "ticket_monitoring", "role_id"),
]


def _fail_on_orphans() -> None:
    """Stop with a readable message if existing rows point at IDs that don't exist,
    instead of letting Postgres reject the constraint halfway through."""
    bind = op.get_bind()
    problems = []
    for _, src, col, tgt, tgt_col in FOREIGN_KEYS:
        rows = bind.execute(sa.text(
            f"SELECT DISTINCT s.{col} FROM {src} s "
            f"LEFT JOIN {tgt} t ON t.{tgt_col} = s.{col} "
            f"WHERE s.{col} IS NOT NULL AND t.{tgt_col} IS NULL ORDER BY 1"
        )).scalars().all()
        if rows:
            problems.append(f"  {src}.{col} has values with no matching {tgt}.{tgt_col}: {rows}")
    if problems:
        raise RuntimeError(
            "Cannot add foreign keys; fix or remove these rows first, then re-run the migration:\n"
            + "\n".join(problems)
        )


def upgrade() -> None:
    if not op.get_context().as_sql:  # skip the data check when only generating SQL
        _fail_on_orphans()
    for name, table, column in NEW_INDEXES:
        op.create_index(name, table, [column])
    for name, src, col, tgt, tgt_col in FOREIGN_KEYS:
        op.create_foreign_key(name, src, tgt, [col], [tgt_col], ondelete="RESTRICT")


def downgrade() -> None:
    for name, src, *_ in reversed(FOREIGN_KEYS):
        op.drop_constraint(name, src, type_="foreignkey")
    for name, table, _ in reversed(NEW_INDEXES):
        op.drop_index(name, table_name=table)
