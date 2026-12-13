"""initial RentIt schema

Revision ID: 0001_initial
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("role", sa.String(20), nullable=False),
        sa.Column("full_name", sa.String(120), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_role", "users", ["role"])
    op.create_table("owner_profiles", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False), sa.Column("phone", sa.String(40), nullable=False), sa.Column("location", sa.String(120), nullable=False), sa.Column("bio", sa.Text(), nullable=False), sa.UniqueConstraint("user_id"))
    op.create_table("renter_profiles", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False), sa.Column("phone", sa.String(40), nullable=False), sa.Column("location", sa.String(120), nullable=False), sa.UniqueConstraint("user_id"))
    op.create_table("products", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("owner_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False), sa.Column("name", sa.String(160), nullable=False), sa.Column("category", sa.String(80), nullable=False), sa.Column("description", sa.Text(), nullable=False), sa.Column("daily_price", sa.Numeric(10,2), nullable=False), sa.Column("pickup_location", sa.String(160), nullable=False), sa.Column("condition", sa.String(80), nullable=False), sa.Column("image_path", sa.String(255), nullable=False), sa.Column("is_available", sa.Boolean(), nullable=False, server_default=sa.true()), sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()))
    op.create_table("bookings", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("product_id", sa.Integer(), sa.ForeignKey("products.id", ondelete="CASCADE"), nullable=False), sa.Column("renter_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False), sa.Column("start_date", sa.Date(), nullable=False), sa.Column("end_date", sa.Date(), nullable=False), sa.Column("rental_days", sa.Integer(), nullable=False), sa.Column("total_price", sa.Numeric(10,2), nullable=False), sa.Column("status", sa.String(20), nullable=False, server_default="pending"), sa.Column("created_at", sa.DateTime(), nullable=False))
    op.create_table("reports", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("product_id", sa.Integer(), sa.ForeignKey("products.id", ondelete="CASCADE"), nullable=False), sa.Column("reason", sa.String(255), nullable=False), sa.Column("status", sa.String(20), nullable=False, server_default="open"), sa.Column("created_at", sa.DateTime(), nullable=False))

def downgrade():
    op.drop_table("reports")
    op.drop_table("bookings")
    op.drop_table("products")
    op.drop_table("renter_profiles")
    op.drop_table("owner_profiles")
    op.drop_index("ix_users_role", table_name="users")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
