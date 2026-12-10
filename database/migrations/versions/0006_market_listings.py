
"""Add Gift Market listings."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql


revision = "0006_market_listings"
down_revision = "0005_gift_catalog"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "market_listings",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            "gift_instance_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("user_gifts.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "seller_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "price",
            sa.BigInteger(),
            nullable=False,
        ),
        sa.Column(
            "status",
            sa.String(20),
            server_default="active",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "sold_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
        sa.UniqueConstraint(
            "gift_instance_id",
            name="uq_market_listing_gift_instance",
        ),
    )

    op.create_index(
        "ix_market_listings_seller_id",
        "market_listings",
        ["seller_id"],
    )

    op.create_index(
        "ix_market_listings_status",
        "market_listings",
        ["status"],
    )


def downgrade():
    op.drop_index(
        "ix_market_listings_status",
        table_name="market_listings",
    )

    op.drop_index(
        "ix_market_listings_seller_id",
        table_name="market_listings",
    )

    op.drop_table("market_listings")
