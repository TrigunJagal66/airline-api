from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


# =====================
# FLIGHTS
# =====================

# 🔹 ADMIN INPUT (create flight)
class FlightCreate(BaseModel):
    flight_number: str = Field(..., min_length=2, max_length=10)
    airline: str = Field(..., min_length=2, max_length=50)

    source: str = Field(..., min_length=3, max_length=3)
    destination: str = Field(..., min_length=3, max_length=3)

    departure_time: datetime
    arrival_time: datetime

    total_seats: int = Field(..., gt=0)
    price: float = Field(..., gt=0)


# 🔹 USER / PUBLIC RESPONSE
class FlightResponse(BaseModel):
    id: int
    flight_number: str
    airline: str

    source: str
    destination: str

    departure_time: datetime
    arrival_time: datetime

    available_seats: int
    price: float
    status: str

    class Config:
        from_attributes = True


# 🔹 ADMIN RESPONSE (optional but interview-grade)
class FlightAdminResponse(FlightResponse):
    total_seats: int
    created_at: datetime
    updated_at: datetime


# =====================
# BOOKINGS
# =====================

class BookingCreate(BaseModel):
    flight_id: int = Field(..., gt=0)
    passenger_name: str = Field(..., min_length=3)


class BookingResponse(BaseModel):
    id: int
    flight_id: int
    passenger_name: str
    status: str

    class Config:
        from_attributes = True


# =====================
# USERS / AUTH
# =====================

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3)
    password: str = Field(..., min_length=6)


class UserResponse(BaseModel):
    id: int
    username: str
    is_active: bool
    role: str

    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
