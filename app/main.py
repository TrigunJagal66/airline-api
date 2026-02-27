from fastapi import FastAPI
from dotenv import load_dotenv
from app.routes import health
from app.core.config import settings
from app.core.exception_handlers import (
    not_found_error_handler,
    conflict_error_handler,
    permission_denied_handler,
    domain_error_handler,
)
from app.core.errors import (
    NotFoundError,
    ConflictError,
    PermissionDeniedError,
    DomainError,
)

from app.routes import flights, bookings, users
from app.routes.admin_analytics import router as admin_analytics_router

# Load environment variables (mainly for local dev; Docker uses env vars directly)
load_dotenv()

app = FastAPI(
    title="Airline Booking API",
    debug=not settings.is_production,
)

# -----------------------------
# Global exception handlers
# -----------------------------
app.add_exception_handler(NotFoundError, not_found_error_handler)
app.add_exception_handler(ConflictError, conflict_error_handler)
app.add_exception_handler(PermissionDeniedError, permission_denied_handler)
app.add_exception_handler(DomainError, domain_error_handler)

# -----------------------------
# Routers
# -----------------------------
app.include_router(flights.router)
app.include_router(bookings.router)
app.include_router(users.router)
app.include_router(admin_analytics_router)
app.include_router(health.router)
