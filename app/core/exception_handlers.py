from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.errors import (
    DomainError,
    NotFoundError,
    ConflictError,
    PermissionDeniedError,
)


def not_found_error_handler(request: Request, exc: NotFoundError):
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc) or "Resource not found"},
    )


def conflict_error_handler(request: Request, exc: ConflictError):
    return JSONResponse(
        status_code=409,
        content={"detail": str(exc) or "Conflict"},
    )


def permission_denied_handler(request: Request, exc: PermissionDeniedError):
    return JSONResponse(
        status_code=403,
        content={"detail": str(exc) or "Permission denied"},
    )


def domain_error_handler(request: Request, exc: DomainError):
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc) or "Bad request"},
    )
