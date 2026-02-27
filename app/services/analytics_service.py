from sqlalchemy.orm import Session
from sqlalchemy import func, case

from app.models.db_models import FlightDB, BookingDB


def bookings_per_flight(db: Session):
    """
    Returns total number of bookings per flight.
    Includes both active and cancelled bookings.
    
    """
    results = (
        db.query(
            FlightDB.id.label("flight_id"),
            FlightDB.source,
            FlightDB.destination,
            func.count(BookingDB.id).label("total_bookings"),
        )
        .outerjoin(BookingDB,BookingDB.flight_id==FlightDB.id)
        .group_by(FlightDB.id)
        .order_by(FlightDB.id)
        .all()
    )
    
    return [
        {
            "flight_id":row.flight_id,
            "source":row.source,
            "destination":row.destination,
            "total_bookings":row.total_bookings,
            
        }
        for row in results
    ]
    
def revenue_per_flight(db):
    """
    Returns total revenue per flight.
    Revenue is calculated using ACTIVE bookings only.
    """

    results = (
        db.query(
            FlightDB.id.label("flight_id"),
            FlightDB.source,
            FlightDB.destination,
            (func.count(BookingDB.id) * FlightDB.price).label("revenue"),
        )
        .outerjoin(
            BookingDB,
            (BookingDB.flight_id == FlightDB.id)
            & (BookingDB.status == "active")
        )
        .group_by(FlightDB.id)
        .order_by(FlightDB.id)
        .all()
    )

    return [
        {
            "flight_id": row.flight_id,
            "source": row.source,
            "destination": row.destination,
            "revenue": row.revenue or 0,
        }
        for row in results
    ]
    
def booking_status_summary(db):
    """
    Returns count of bookings grouped by status.
    Example: { "active": 120, "cancelled": 30 }
    
    """
    
    results =(
        db.query(
            BookingDB.status,
            func.count(BookingDB.id).label("count"),
        )
        .group_by(BookingDB.status)
        .all()
    )
    summary = {"active":0, "cancelled":0}
    
    for row in results:
        summary[row.status]=row.count
        
    return summary

def seat_utilization_per_flight(db):
    """
    Returns seat utilization percentage per flight.
    """

    results = db.query(FlightDB).order_by(FlightDB.id).all()

    utilization = []

    for flight in results:
        booked_seats = flight.total_seats - flight.available_seats

        utilization_percent = (
            (booked_seats / flight.total_seats) * 100
            if flight.total_seats > 0
            else 0
        )

        utilization.append(
            {
                "flight_id": flight.id,
                "source": flight.source,
                "destination": flight.destination,
                "utilization_percent": round(utilization_percent, 2),
            }
        )

    return utilization



    

