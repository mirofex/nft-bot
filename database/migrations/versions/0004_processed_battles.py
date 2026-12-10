"""Add processed battles."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql


revision = "0004_processed_battles"
down_revision = "0003_league_ratings"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "processed_battles",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            "match_id",
            sa.String(length=100),
            nullable=False,
        ),
        sa.Column(
            "first_user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "second_user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint(
            "match_id",
            name="uq_processed_battle_match_id",
        ),
    )


def downgrade():
    op.drop_table("processed_battles")
