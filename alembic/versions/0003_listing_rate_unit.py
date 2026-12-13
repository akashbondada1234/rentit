"""add listing rate unit

Revision ID: 0003_listing_rate_unit
Revises: 0002_reference_alignment
"""
from alembic import op
import sqlalchemy as sa

revision = "0003_listing_rate_unit"
down_revision = "0002_reference_alignment"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("products", sa.Column("rate_unit", sa.String(20), nullable=False, server_default="day"))

def downgrade():
    op.drop_column("products", "rate_unit")
