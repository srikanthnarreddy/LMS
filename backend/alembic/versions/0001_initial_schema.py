"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-11-30

"""
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

product_type_enum = postgresql.ENUM(
    "Cards", "Loan", "Insurance", "Real Estate", name="product_type_enum", create_type=False
)
role_enum = postgresql.ENUM("Executive", "Team Member", "Manager", name="role_enum", create_type=False)
priority_enum = postgresql.ENUM("Low", "Medium", "High", "Critical", name="priority_enum", create_type=False)
sentiment_enum = postgresql.ENUM("Calm", "Frustrated", "Angry", "Neutral", name="sentiment_enum",create_type=False)
ticket_status_enum = postgresql.ENUM(
    "New", "Under Review", "Reassigned", "Resolved",
    "Pending Closure Approval", "Closed", "Returned to Team",
    name="ticket_status_enum", create_type=False
)


def upgrade() -> None:
    bind = op.get_bind()
    for enum in (product_type_enum, role_enum, priority_enum, sentiment_enum, ticket_status_enum):
        enum.create(bind, checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("username", sa.String(80), nullable=False),
        sa.Column("full_name", sa.String(120), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("role", role_enum, nullable=False),
        sa.Column("team", product_type_enum, nullable=True),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime, nullable=True),
    )
    op.create_index("ix_users_username", "users", ["username"], unique=True)

    op.create_table(
        "tickets",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("ticket_number", sa.String(20), nullable=False),
        sa.Column("customer_name", sa.String(120), nullable=False),
        sa.Column("contact_details", sa.String(255), nullable=False),
        sa.Column("product_type", product_type_enum, nullable=False),
        sa.Column("issue_description", sa.Text, nullable=False),
        sa.Column("sentiment", sentiment_enum, nullable=False),
        sa.Column("requested_outcome", sa.Text, nullable=False),
        sa.Column("priority", priority_enum, nullable=False),
        sa.Column("sla_due_at", sa.DateTime, nullable=False),
        sa.Column("status", ticket_status_enum, nullable=False),
        sa.Column("owner_team", product_type_enum, nullable=False),
        sa.Column("owner_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("resolution_notes", sa.Text, nullable=True),
        sa.Column("manager_feedback", sa.Text, nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=True),
        sa.Column("updated_at", sa.DateTime, nullable=True),
        sa.Column("closed_at", sa.DateTime, nullable=True),
    )
    op.create_index("ix_tickets_ticket_number", "tickets", ["ticket_number"], unique=True)

    op.create_table(
        "ticket_history",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("ticket_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("tickets.id"), nullable=False),
        sa.Column("action", sa.String(60), nullable=False),
        sa.Column("from_team", product_type_enum, nullable=True),
        sa.Column("to_team", product_type_enum, nullable=True),
        sa.Column("actor_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=True),
    )


def downgrade() -> None:
    op.drop_table("ticket_history")
    op.drop_index("ix_tickets_ticket_number", table_name="tickets")
    op.drop_table("tickets")
    op.drop_index("ix_users_username", table_name="users")
    op.drop_table("users")
    bind = op.get_bind()
    for enum in (ticket_status_enum, sentiment_enum, priority_enum, role_enum, product_type_enum):
        enum.drop(bind, checkfirst=True)
