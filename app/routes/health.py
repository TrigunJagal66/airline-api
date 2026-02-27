from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database.session import get_db

router = APIRouter(
    prefix="/health",
    tags=["Health"]
)


@router.get("/live")
def liveness_check():
    """
    Liveness probe.
    Confirms the application process is running.
    """
    return {"status": "alive"}


@router.get("/ready")
def readiness_check(db: Session = Depends(get_db)):
    """
    Readiness probe.
    Confirms the application is ready to receive traffic.
    """
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        return {"status": "not ready"}

    return {"status": "ready"}
