from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.auth import require_role
from app.services import analytics_service

router = APIRouter(
    prefix="/admin/analytics",
    tags=["Admin Analytics"],
    dependencies=[Depends(require_role("admin"))],
)


@router.get("/bookings-per-flight")
def bookings_per_flight(db: Session = Depends(get_db)):
    return analytics_service.bookings_per_flight(db)

@router.get("/revenue-per-flight")
def revenue_per_flight(db:Session=Depends(get_db)):
    return analytics_service.revenue_per_flight(db)

@router.get("/booking-status")
def booking_status(db:Session = Depends(get_db)):
    return analytics_service.booking_status_summary(db)

@router.get("/seat-utilization")
def seat_utilization(db: Session = Depends(get_db)):
    return analytics_service.seat_utilization_per_flight(db)

