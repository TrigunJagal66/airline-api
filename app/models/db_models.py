from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey,
    CheckConstraint,
    DateTime,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database.base import Base


class FlightDB(Base):
    __tablename__ = "flights"

    id = Column(Integer, primary_key=True, index=True)

    # ✈️ Flight identity
    flight_number = Column(String, nullable=False)
    airline = Column(String, nullable=False)

    # 🌍 Route
    source = Column(String(3), nullable=False)
    destination = Column(String(3), nullable=False)

    # ⏱️ Timing
    departure_time = Column(DateTime, nullable=False)
    arrival_time = Column(DateTime, nullable=False)

    # 🪑 Seats & pricing
    total_seats = Column(Integer, nullable=False)
    available_seats = Column(Integer, nullable=False)
    price = Column(Integer, nullable=False)

    # 📌 Status
    status = Column(String, nullable=False, default="scheduled")

    # 🧾 Audit
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )

    __table_args__ = (
        
        CheckConstraint(
            "available_seats >= 0",
            name="ck_available_seats_non_negative"
        ),
        CheckConstraint(
            "available_seats <= total_seats",
            name="ck_available_seats_not_exceed_total"
        ),

        # Time safety
        CheckConstraint(
            "arrival_time > departure_time",
            name="ck_arrival_after_departure"
        ),
    )

    bookings = relationship(
        "BookingDB",
        back_populates="flight",
        cascade="all, delete-orphan"
    )



class BookingDB(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    passenger_name = Column(String, nullable=False)

    flight_id = Column(
        Integer,
        ForeignKey("flights.id", ondelete="RESTRICT"),
        nullable=False
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False
    )

    idempotency_key = Column(String, nullable=True)

    status = Column(String, nullable=False, default="active")

    created_at = Column(DateTime, default=datetime.utcnow)
    cancelled_at = Column(DateTime, nullable=True)

    # ✅ refund fields
    refund_amount = Column(Integer, nullable=True)
    refunded_at = Column(DateTime, nullable=True)

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "flight_id",
            name="uq_user_flight_booking"
        ),
        UniqueConstraint(
            "user_id",
            "idempotency_key",
            name="uq_user_idempotency_key"
        ),
    )

    # ✅ THESE TWO LINES MUST EXIST
    flight = relationship("FlightDB", back_populates="bookings")
    user = relationship("UserDB", back_populates="bookings")


class UserDB(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    role = Column(String, nullable=False, default="user")

    bookings = relationship("BookingDB", back_populates="user")
    
class RefreshTokenDB(Base):
    __tablename__ = "refresh_tokens"

    id = Column(Integer, primary_key=True, index=True)

    token = Column(String, nullable=False, unique=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    is_revoked = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("UserDB")
