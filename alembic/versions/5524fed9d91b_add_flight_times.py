from alembic import op
import sqlalchemy as sa
from datetime import datetime

revision = "5524fed9d91b"
down_revision = "d917e75ed687"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1️⃣ Add columns as NULLABLE first
    op.add_column("flights", sa.Column("flight_number", sa.String(), nullable=True))
    op.add_column("flights", sa.Column("airline", sa.String(), nullable=True))
    op.add_column("flights", sa.Column("departure_time", sa.DateTime(), nullable=True))
    op.add_column("flights", sa.Column("arrival_time", sa.DateTime(), nullable=True))
    op.add_column("flights", sa.Column("status", sa.String(), nullable=True))
    op.add_column("flights", sa.Column("created_at", sa.DateTime(), nullable=True))
    op.add_column("flights", sa.Column("updated_at", sa.DateTime(), nullable=True))

    # 2️⃣ Backfill existing rows
    op.execute(
        """
        UPDATE flights
        SET
            flight_number = 'UNKNOWN',
            airline = 'UNKNOWN',
            departure_time = NOW(),
            arrival_time = NOW() + INTERVAL '1 hour',
            status = 'scheduled',
            created_at = NOW(),
            updated_at = NOW()
        """
    )

    # 3️⃣ Make columns NOT NULL
    op.alter_column("flights", "flight_number", nullable=False)
    op.alter_column("flights", "airline", nullable=False)
    op.alter_column("flights", "departure_time", nullable=False)
    op.alter_column("flights", "arrival_time", nullable=False)
    op.alter_column("flights", "status", nullable=False)
    op.alter_column("flights", "created_at", nullable=False)
    op.alter_column("flights", "updated_at", nullable=False)

    # 4️⃣ Business constraints
    op.create_check_constraint(
        "ck_arrival_after_departure",
        "flights",
        "arrival_time > departure_time",
    )

    op.create_check_constraint(
        "ck_flight_status_valid",
        "flights",
        "status IN ('scheduled', 'cancelled', 'departed')",
    )


def downgrade() -> None:
    op.drop_constraint("ck_flight_status_valid", "flights", type_="check")
    op.drop_constraint("ck_arrival_after_departure", "flights", type_="check")

    op.drop_column("flights", "updated_at")
    op.drop_column("flights", "created_at")
    op.drop_column("flights", "status")
    op.drop_column("flights", "arrival_time")
    op.drop_column("flights", "departure_time")
    op.drop_column("flights", "airline")
    op.drop_column("flights", "flight_number")
