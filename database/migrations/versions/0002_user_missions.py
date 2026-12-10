
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0002_user_missions"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "user_missions",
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
        sa.Column("mission_id", sa.String(100), nullable=False),
        sa.Column("mission_type", sa.String(20), nullable=False),
        sa.Column("period_start", sa.Date(), nullable=False),
        sa.Column("progress", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("target", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="active"),
        sa.Column("reward_coins", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("reward_gems", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("reward_experience", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("claimed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint(
            "user_id",
            "mission_id",
            "period_start",
            name="uq_user_mission_period",
        ),
    )

    op.create_index(
        "ix_user_missions_user_id",
        "user_missions",
        ["user_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_user_missions_user_id", table_name="user_missions")
    op.drop_table("user_missions")
