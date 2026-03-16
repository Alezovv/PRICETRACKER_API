"""initial tables

Revision ID: 0001_initial
Revises: 
Create Date: 2026-03-16
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "tracked_assets",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source", sa.String(length=50), nullable=False),
        sa.Column("external_id", sa.String(length=200), nullable=False),
        sa.Column("currency", sa.String(length=10), nullable=False),
        sa.Column("target_price", sa.Numeric(18, 8), nullable=False),
        sa.Column("last_price", sa.Numeric(18, 8), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_tracked_assets_user_id", "tracked_assets", ["user_id"], unique=False)

    op.create_table(
        "price_history",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("tracked_asset_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("price", sa.Numeric(18, 8), nullable=False),
        sa.ForeignKeyConstraint(["tracked_asset_id"], ["tracked_assets.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_price_history_tracked_asset_id", "price_history", ["tracked_asset_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_price_history_tracked_asset_id", table_name="price_history")
    op.drop_table("price_history")
    op.drop_index("ix_tracked_assets_user_id", table_name="tracked_assets")
    op.drop_table("tracked_assets")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")

