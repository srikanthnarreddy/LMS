"""employees table

Revision ID: 0003_employees
Revises: 0002_customers
Create Date: 2026-12-01

"""
import sqlalchemy as sa

from alembic import op

revision = "0003_employees"
down_revision = "0002_customers"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "employees",
        sa.Column("emp_id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("team_id", sa.Integer, nullable=True),
        sa.Column("emp_name", sa.String(120), nullable=False),
        sa.Column("emp_role", sa.Integer, nullable=True),
        sa.Column("emp_doj", sa.Date, nullable=False),
        sa.Column("mobile_no", sa.BigInteger, nullable=False),
        sa.Column(
            "emp_manager", sa.Integer,
            sa.ForeignKey("employees.emp_id", ondelete="SET NULL"), nullable=True,
        ),
        sa.Column("emp_relieving", sa.Integer, nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=True),
        sa.Column("updated_at", sa.DateTime, nullable=True),
    )
    op.create_index("ix_employees_mobile_no", "employees", ["mobile_no"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_employees_mobile_no", table_name="employees")
    op.drop_table("employees")
