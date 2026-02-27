from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.models.db_models import FlightDB , BookingDB
from app.core.errors import NotFoundError, ConflictError , DomainError

def create_flight(
    db: Session,
    *,
    flight_number: str,
    airline: str,
    source: str,
    destination: str,
    departure_time: datetime,
    arrival_time: datetime,
    total_seats: int,
    price: float,
) -> FlightDB:

    # 🔒 Business validation (fail fast)
    if arrival_time <= departure_time:
        raise DomainError("Arrival time must be after departure time")

    flight = FlightDB(
        flight_number=flight_number.upper(),
        airline=airline,
        source=source.upper(),
        destination=destination.upper(),
        departure_time=departure_time,
        arrival_time=arrival_time,
        total_seats=total_seats,
        available_seats=total_seats,  # system-controlled
        price=price,
        status="scheduled",
    )

    db.add(flight)
    db.commit()
    db.refresh(flight)

    return flight




def get_flights(
    db: Session,
    *,
    page: int,
    limit: int,
) -> List[FlightDB]:

    if page < 1 or limit < 1:
        raise DomainError("Page and limit must be greater than 0")

    offset = (page - 1) * limit

    return (
        db.query(FlightDB)
        .order_by(FlightDB.departure_time)
        .offset(offset)
        .limit(limit)
        .all()
    )



def search_flights(
    db: Session,
    *,
    source: Optional[str],
    destination: Optional[str],
) -> List[FlightDB]:

    query = db.query(FlightDB).filter(FlightDB.status == "scheduled")

    if source:
        query = query.filter(FlightDB.source == source.upper())

    if destination:
        query = query.filter(FlightDB.destination == destination.upper())

    return query.order_by(FlightDB.departure_time).all()



def get_flight_by_id(
    db: Session,
    *,
    flight_id: int
) -> FlightDB:
    flight = db.query(FlightDB).filter(FlightDB.id == flight_id).first()

    if not flight:
        raise NotFoundError("Flight not found")

    return flight


def update_flight(
    db: Session,
    *,
    flight_id: int,
    source: str,
    destination: str,
    total_seats: int,
    price: float,
) -> FlightDB:

    flight = db.query(FlightDB).filter(FlightDB.id == flight_id).first()

    if not flight:
        raise NotFoundError("Flight not found")

    booked_seats = flight.total_seats - flight.available_seats

    if total_seats < booked_seats:
        raise ConflictError(
            "Total seats cannot be less than existing bookings"
        )

    flight.source = source.upper()
    flight.destination = destination.upper()
    flight.total_seats = total_seats
    flight.available_seats = total_seats - booked_seats
    flight.price = price

    db.commit()
    db.refresh(flight)

    return flight

def delete_flight(
    db: Session,
    *,
    flight_id: int,
) -> None:

    flight = db.query(FlightDB).filter(FlightDB.id == flight_id).first()

    if not flight:
        raise NotFoundError("Flight not found")

    if flight.bookings:
        raise ConflictError(
            "Cannot delete flight with existing bookings"
        )

    db.delete(flight)
    db.commit()
    
def cancel_flight(
    db: Session,
    *,
    flight_id: int,
) -> None:

    flight = (
        db.query(FlightDB)
        .filter(FlightDB.id == flight_id)
        .with_for_update()
        .first()
    )

    if not flight:
        raise NotFoundError("Flight not found")

    if flight.status == "cancelled":
        raise ConflictError("Flight is already cancelled")

    # 🚫 Cannot cancel after departure (real rule)
    now = datetime.utcnow()
    if now >= flight.departure_time:
        raise ConflictError("Cannot cancel flight after departure")

    # 1️⃣ Cancel all active bookings
    active_bookings = (
        db.query(BookingDB)
        .filter(
            BookingDB.flight_id == flight.id,
            BookingDB.status == "active"
        )
        .all()
    )

    for booking in active_bookings:
        booking.status = "cancelled"
        booking.cancelled_at = datetime.utcnow()

    # 2️⃣ Reset seat availability
    flight.available_seats = flight.total_seats

    # 3️⃣ Update flight status
    flight.status = "cancelled"

    db.commit()
