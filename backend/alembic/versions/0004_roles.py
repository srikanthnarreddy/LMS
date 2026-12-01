"""roles table

Revision ID: 0004_roles
Revises: 0003_employees
Create Date: 2026-12-01

"""
import sqlalchemy as sa

from alembic import op

revision = "0004_roles"
down_revision = "0003_employees"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "roles",
        sa.Column("role_id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("role_name", sa.String(100), nullable=False),
        sa.Column("created_at", sa.DateTime, nullable=True),
        sa.Column("updated_at", sa.DateTime, nullable=True),
    )
    op.create_index("ix_roles_role_name", "roles", ["role_name"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_roles_role_name", table_name="roles")
    op.drop_table("roles")
