from fastapi import APIRouter, HTTPException, Query, Depends, status
from typing import List
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.schemas import (
    FlightCreate,
    FlightResponse,
    FlightAdminResponse,
)
from app.core.auth import require_role
from app.services import flight_service
from app.core.errors import DomainError, NotFoundError, ConflictError

router = APIRouter(prefix="/flights", tags=["Flights"])


# =========================
# ADMIN: ADD FLIGHT
# =========================
@router.post(
    "",
    response_model=FlightAdminResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role("admin"))],
)
def add_flight(
    flight: FlightCreate,
    db: Session = Depends(get_db),
):
    try:
        return flight_service.create_flight(
            db=db,
            flight_number=flight.flight_number,
            airline=flight.airline,
            source=flight.source,
            destination=flight.destination,
            departure_time=flight.departure_time,
            arrival_time=flight.arrival_time,
            total_seats=flight.total_seats,
            price=flight.price,
        )
    except DomainError as e:
        raise HTTPException(status_code=400, detail=str(e))


# =========================
# USER: LIST FLIGHTS
# =========================
@router.get(
    "",
    response_model=List[FlightResponse],
)
def get_all_flights(
    page: int = 1,
    limit: int = Query(5, le=50),
    db: Session = Depends(get_db),
):
    return flight_service.get_flights(
        db=db,
        page=page,
        limit=limit,
    )


# =========================
# USER: SEARCH FLIGHTS
# =========================
@router.get(
    "/search",
    response_model=List[FlightResponse],
)
def search_flights(
    source: str | None = None,
    destination: str | None = None,
    db: Session = Depends(get_db),
):
    return flight_service.search_flights(
        db=db,
        source=source,
        destination=destination,
    )


# =========================
# USER: GET FLIGHT BY ID
# =========================
@router.get(
    "/{flight_id}",
    response_model=FlightResponse,
)
def get_flight_by_id(
    flight_id: int,
    db: Session = Depends(get_db),
):
    try:
        return flight_service.get_flight_by_id(
            db=db,
            flight_id=flight_id,
        )
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


# =========================
# ADMIN: DELETE FLIGHT
# =========================
@router.delete(
    "/{flight_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_role("admin"))],
)
def delete_flight(
    flight_id: int,
    db: Session = Depends(get_db),
):
    try:
        flight_service.delete_flight(
            db=db,
            flight_id=flight_id,
        )
    except (NotFoundError, ConflictError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    
# =========================
# ADMIN: CANCEL FLIGHT
# =========================
@router.post(
    "/{flight_id}/cancel",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_role("admin"))],
)
def cancel_flight(
    flight_id: int,
    db: Session = Depends(get_db),
):
    try:
        flight_service.cancel_flight(
            db=db,
            flight_id=flight_id,
        )
        return {"message": "Flight cancelled successfully"}
    except (DomainError, NotFoundError, ConflictError) as e:
        raise HTTPException(status_code=400, detail=str(e))

