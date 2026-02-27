"""add idempotency key to bookings

Revision ID: 1553e34afaec
Revises: 6ad701213b3e
Create Date: 2026-01-15 22:30:46.558571

"""
from alembic import op
import sqlalchemy as sa

revision = "1553e34afaec"
down_revision = "6ad701213b3e"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "bookings",
        sa.Column("idempotency_key", sa.String(), nullable=True),
    )

    op.create_unique_constraint(
        "uq_user_idempotency_key",
        "bookings",
        ["user_id", "idempotency_key"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_user_idempotency_key",
        "bookings",
        type_="unique",
    )
    op.drop_column("bookings", "idempotency_key")
