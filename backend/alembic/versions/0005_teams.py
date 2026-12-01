"""teams table

Revision ID: 0005_teams
Revises: 0004_roles
Create Date: 2026-12-01

"""
import sqlalchemy as sa

from alembic import op

revision = "0005_teams"
down_revision = "0004_roles"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "teams",
        sa.Column("team_id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("team_name", sa.String(100), nullable=False),
        sa.Column("created_at", sa.DateTime, nullable=True),
        sa.Column("updated_at", sa.DateTime, nullable=True),
    )
    op.create_index("ix_teams_team_name", "teams", ["team_name"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_teams_team_name", table_name="teams")
    op.drop_table("teams")
