"""add listing created timestamp

Revision ID: 0004_product_created_at
Revises: 0003_listing_rate_unit
"""
from alembic import op
import sqlalchemy as sa

revision = "0004_product_created_at"
down_revision = "0003_listing_rate_unit"
branch_labels = None
depends_on = None


def upgrade():
    # SQLite cannot add a column with a non-constant default directly, so use
    # batch mode to recreate the table with the timestamp column and default.
    with op.batch_alter_table("products", recreate="always") as batch:
        batch.add_column(
            sa.Column("created_at", sa.DateTime(), nullable=False,
                      server_default=sa.text("CURRENT_TIMESTAMP"))
        )


def downgrade():
    with op.batch_alter_table("products", recreate="always") as batch:
        batch.drop_column("created_at")
