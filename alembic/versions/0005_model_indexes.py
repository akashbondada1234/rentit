"""create indexes declared by the ORM models

Revision ID: 0005_model_indexes
Revises: 0004_product_created_at
"""
from alembic import op

revision = "0005_model_indexes"
down_revision = "0004_product_created_at"
branch_labels = None
depends_on = None

INDEXES = [
    ("ix_products_owner_id", "products", ["owner_id"]),
    ("ix_products_name", "products", ["name"]),
    ("ix_products_category", "products", ["category"]),
    ("ix_products_pickup_location", "products", ["pickup_location"]),
    ("ix_bookings_product_id", "bookings", ["product_id"]),
    ("ix_bookings_renter_id", "bookings", ["renter_id"]),
    ("ix_bookings_status", "bookings", ["status"]),
    ("ix_reports_product_id", "reports", ["product_id"]),
]


def upgrade():
    for name, table, columns in INDEXES:
        op.create_index(name, table, columns, if_not_exists=True)


def downgrade():
    for name, table, _columns in reversed(INDEXES):
        op.drop_index(name, table_name=table, if_exists=True)
