"""align booking status with the project handbook

Revision ID: 0002_reference_alignment
Revises: 0001_initial
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_reference_alignment"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

def upgrade():
    op.execute(sa.text("UPDATE bookings SET status = 'pending' WHERE status = 'requested'"))

def downgrade():
    op.execute(sa.text("UPDATE bookings SET status = 'requested' WHERE status = 'pending'"))
