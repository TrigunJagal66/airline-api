"""add refund fields to bookings

Revision ID: 546c2d433ba6
Revises: 1553e34afaec
Create Date: 2026-01-16 19:49:58.243709

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '546c2d433ba6'
down_revision: Union[str, Sequence[str], None] = '1553e34afaec'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.add_column(
        "bookings",
        sa.Column("refund_amount", sa.Integer(), nullable=True)
    )
    op.add_column(
        "bookings",
        sa.Column("refunded_at", sa.DateTime(), nullable=True)
    )


def downgrade():
    op.drop_column("bookings", "refunded_at")
    op.drop_column("bookings", "refund_amount")

