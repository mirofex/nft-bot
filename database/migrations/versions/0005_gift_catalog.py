"""Add gift catalog and user gifts."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql


revision = "0005_gift_catalog"
down_revision = "0004_processed_battles"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "gift_catalog",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            nullable=False,
        ),
        sa.Column("telegram_gift_id", sa.String(150), nullable=False),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("collection_name", sa.String(150), nullable=True),
        sa.Column("rarity", sa.Integer(), server_default="1", nullable=False),
        sa.Column("power", sa.Integer(), server_default="10", nullable=False),
        sa.Column("defense", sa.Integer(), server_default="10", nullable=False),
        sa.Column("speed", sa.Integer(), server_default="10", nullable=False),
        sa.Column("luck", sa.Integer(), server_default="0", nullable=False),
        sa.Column("image_url", sa.String(500), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint(
            "telegram_gift_id",
            name="uq_gift_catalog_telegram_gift_id",
        ),
    )

    op.create_index(
        "ix_gift_catalog_telegram_gift_id",
        "gift_catalog",
        ["telegram_gift_id"],
    )

    op.create_table(
        "user_gifts",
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
            "telegram_gift_id",
            sa.String(150),
            sa.ForeignKey(
                "gift_catalog.telegram_gift_id",
                ondelete="CASCADE",
            ),
            nullable=False,
        ),
        sa.Column(
            "is_verified",
            sa.Boolean(),
            server_default=sa.false(),
            nullable=False,
        ),
        sa.Column(
            "acquired_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint(
            "user_id",
            "telegram_gift_id",
            name="uq_user_telegram_gift",
        ),
    )

    op.create_index(
        "ix_user_gifts_user_id",
        "user_gifts",
        ["user_id"],
    )


def downgrade():
    op.drop_index("ix_user_gifts_user_id", table_name="user_gifts")
    op.drop_table("user_gifts")

    op.drop_index(
        "ix_gift_catalog_telegram_gift_id",
        table_name="gift_catalog",
    )
    op.drop_table("gift_catalog")
