from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from fastapi import APIRouter, Depends, status, Header

from app.database.session import get_db
from app.core.auth import get_current_user, require_role
from app.models.db_models import UserDB
from app.schemas.schemas import BookingCreate, BookingResponse
from app.services import booking_service

router = APIRouter(prefix="/bookings", tags=["Bookings"])


@router.post("", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(
    booking: BookingCreate,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
):
    return booking_service.create_booking(
        db=db,
        user=current_user,
        flight_id=booking.flight_id,
        passenger_name=booking.passenger_name,
        idempotency_key=idempotency_key,
    )



@router.get(
    "",
    response_model=List[BookingResponse],
    dependencies=[Depends(require_role("admin"))]
)
def get_all_bookings(db: Session = Depends(get_db)):
    return booking_service.get_all_bookings(db)


@router.delete("/{booking_id}", status_code=status.HTTP_200_OK)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user)
):
    booking_service.cancel_booking(
        db,
        user=current_user,
        booking_id=booking_id
    )
    return {"message": "Booking cancelled successfully"}


@router.get("/me", response_model=List[BookingResponse])
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user)
):
    return booking_service.get_user_bookings(db, user=current_user)


@router.post("/{booking_id}/refund", status_code=status.HTTP_200_OK)
def refund_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user),
):
    booking_service.refund_booking(
        db=db,
        user=current_user,
        booking_id=booking_id,
    )
    return {"message": "Refund processed successfully"}

