from sqlalchemy.orm import Session
from datetime import datetime , timedelta
from sqlalchemy.exc import IntegrityError
from app.core.config import settings
from app.models.db_models import BookingDB, FlightDB, UserDB
from app.core.auth import is_admin
from app.core.errors import (
    NotFoundError,
    ConflictError,
    PermissionDeniedError,
)

def create_booking(
    db: Session,
    *,
    user: UserDB,
    flight_id: int,
    passenger_name: str,
    idempotency_key: str | None = None,
) -> BookingDB:

    flight = (
        db.query(FlightDB)
        .filter(FlightDB.id == flight_id)
        .with_for_update()
        .first()
    )

    if not flight:
        raise NotFoundError("Flight not found")

    # ⛔ cannot book cancelled / inactive flights
    if flight.status != "scheduled":
        raise ConflictError(
            f"Cannot book flight with status '{flight.status}'"
        )

    now = datetime.utcnow()
    if now >= flight.departure_time:
        raise ConflictError("Cannot book a flight after departure")

    # 🔁 IDEMPOTENCY CHECK
    if idempotency_key:
        existing = db.query(BookingDB).filter(
            BookingDB.user_id == user.id,
            BookingDB.idempotency_key == idempotency_key,
        ).first()

        if existing:
            return existing

    if flight.available_seats <= 0:
        raise ConflictError("No seats available")

    existing_booking = db.query(BookingDB).filter(
        BookingDB.user_id == user.id,
        BookingDB.flight_id == flight_id,
        BookingDB.status == "active"
    ).first()

    if existing_booking:
        raise ConflictError("Duplicate booking")

    booking = BookingDB(
        passenger_name=passenger_name,
        flight_id=flight_id,
        user_id=user.id,
        idempotency_key=idempotency_key,
    )

    db.add(booking)
    flight.available_seats -= 1

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = db.query(BookingDB).filter(
            BookingDB.user_id == user.id,
            BookingDB.idempotency_key == idempotency_key,
        ).first()
        if existing:
            return existing
        raise

    db.refresh(booking)
    return booking




def cancel_booking(
    db: Session,
    *,
    user: UserDB,
    booking_id: int
) -> None:

    booking = db.query(BookingDB).filter(
        BookingDB.id == booking_id,
        BookingDB.status == "active"
    ).first()

    if not booking:
        raise NotFoundError("Booking not found")

    if not is_admin(user) and booking.user_id != user.id:
        raise PermissionDeniedError("Not allowed")

    flight = (
        db.query(FlightDB)
        .filter(FlightDB.id == booking.flight_id)
        .with_for_update()
        .first()
    )

    if not flight:
        raise NotFoundError("Flight not found")

    # ⛔ NEW RULE: cannot cancel after departure
    now = datetime.utcnow()
    if now >= flight.departure_time:
        raise ConflictError("Cannot cancel booking after flight departure")

    booking.status = "cancelled"
    booking.cancelled_at = datetime.utcnow()
    flight.available_seats += 1

    db.commit()



def get_user_bookings(
    db: Session,
    *,
    user: UserDB
):
    return db.query(BookingDB).filter(
        BookingDB.user_id == user.id,
        BookingDB.status == "active"
    ).all()


def get_all_bookings(db: Session):
    return db.query(BookingDB).all()


def refund_booking(
    db: Session,
    *,
    user: UserDB,
    booking_id: int,
):
    booking = db.query(BookingDB).filter(
        BookingDB.id == booking_id,
        BookingDB.status == "cancelled",
    ).first()

    if not booking:
        raise NotFoundError("Booking not eligible for refund")

    if not is_admin(user) and booking.user_id != user.id:
        raise PermissionDeniedError("Not allowed")

    refund_deadline = booking.created_at + timedelta(
        hours=settings.REFUND_WINDOW_HOURS
    )

    if datetime.utcnow() > refund_deadline:
        raise ConflictError("Refund window expired")

    booking.status = "refunded"
    booking.refunded_at = datetime.utcnow()
    booking.refund_amount = booking.flight.price

    db.commit()
