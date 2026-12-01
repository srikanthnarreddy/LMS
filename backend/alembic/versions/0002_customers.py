"""customers table

Revision ID: 0002_customers
Revises: 0001_initial
Create Date: 2026-12-01

"""
import sqlalchemy as sa

from alembic import op

revision = "0002_customers"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "customers",
        sa.Column("cust_id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("cust_name", sa.String(120), nullable=False),
        sa.Column("mobile_no", sa.BigInteger, nullable=False),
        sa.Column("cust_profession", sa.CHAR(50), nullable=True),
        sa.Column("cust_salary_range", sa.Integer, nullable=True),
        sa.Column("cust_created_date", sa.Date, nullable=False, server_default=sa.func.current_date()),
        sa.Column("created_at", sa.DateTime, nullable=True),
        sa.Column("updated_at", sa.DateTime, nullable=True),
    )
    op.create_index("ix_customers_mobile_no", "customers", ["mobile_no"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_customers_mobile_no", table_name="customers")
    op.drop_table("customers")
