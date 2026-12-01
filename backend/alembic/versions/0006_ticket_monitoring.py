"""ticket_monitoring table

Revision ID: 0006_ticket_monitoring
Revises: 0005_teams
Create Date: 2026-12-01

"""
import sqlalchemy as sa

from alembic import op

revision = "0006_ticket_monitoring"
down_revision = "0005_teams"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "ticket_monitoring",
        sa.Column("tm_id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("case_id", sa.String(50), nullable=False),
        sa.Column("customer_id", sa.Integer, nullable=True),
        sa.Column("role_id", sa.Integer, nullable=True),
        sa.Column("cust_mobile_no", sa.String(20), nullable=True),
        sa.Column("team_id", sa.Integer, nullable=True),
        sa.Column("status", sa.Text, nullable=False),
        sa.Column("handler_id", sa.Integer, nullable=True),
        sa.Column("comments", sa.String(500), nullable=True),
        sa.Column("date", sa.Date, nullable=False, server_default=sa.func.current_date()),
        sa.Column("created_at", sa.DateTime, nullable=True),
        sa.Column("updated_at", sa.DateTime, nullable=True),
    )
    op.create_index("ix_ticket_monitoring_case_id", "ticket_monitoring", ["case_id"])
    op.create_index("ix_ticket_monitoring_customer_id", "ticket_monitoring", ["customer_id"])
    op.create_index("ix_ticket_monitoring_team_id", "ticket_monitoring", ["team_id"])
    op.create_index("ix_ticket_monitoring_handler_id", "ticket_monitoring", ["handler_id"])


def downgrade() -> None:
    for column in ("handler_id", "team_id", "customer_id", "case_id"):
        op.drop_index(f"ix_ticket_monitoring_{column}", table_name="ticket_monitoring")
    op.drop_table("ticket_monitoring")
