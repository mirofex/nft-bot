"""Add user league ratings."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql


revision = "0003_league_ratings"
down_revision = "0002_user_missions"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "user_ratings",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "mode",
            sa.String(length=30),
            nullable=False,
            server_default="quick",
        ),
        sa.Column(
            "season_id",
            sa.String(length=30),
            nullable=False,
            server_default="season_1",
        ),
        sa.Column(
            "rating",
            sa.Integer(),
            nullable=False,
            server_default="1000",
        ),
        sa.Column(
            "wins",
            sa.Integer(),
            nullable=False,
            server_default="0",
        ),
        sa.Column(
            "losses",
            sa.Integer(),
            nullable=False,
            server_default="0",
        ),
        sa.Column(
            "draws",
            sa.Integer(),
            nullable=False,
            server_default="0",
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint(
            "user_id",
            "mode",
            "season_id",
            name="uq_user_rating_mode_season",
        ),
    )

    op.create_index(
        "ix_user_ratings_user_id",
        "user_ratings",
        ["user_id"],
    )


def downgrade():
    op.drop_index(
        "ix_user_ratings_user_id",
        table_name="user_ratings",
    )
    op.drop_table("user_ratings")
