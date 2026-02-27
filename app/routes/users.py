from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from sqlalchemy.exc import IntegrityError
from app.database.session import get_db
from app.models.db_models import UserDB, RefreshTokenDB
from app.schemas.schemas import UserCreate, UserResponse
from app.core.security import hash_password, verify_password
from app.core.jwt import create_access_token, create_refresh_token
from app.core.auth import get_current_user
from app.core.config import settings


router = APIRouter(prefix="/users", tags=["Users"])


# =========================
# SIGNUP
# =========================
@router.post(
    "/signup",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def signup(user: UserCreate, db: Session = Depends(get_db)):
    try:
        new_user = UserDB(
            username=user.username,
            hashed_password=hash_password(user.password),
            role="user"
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Username already exists"
        )

# =========================
# LOGIN (ACCESS + REFRESH)
# =========================
@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),   # ✅ REQUIRED
):
    user = (
        db.query(UserDB)
        .filter(UserDB.username == form_data.username)
        .first()
    )

    if not user or not verify_password(
        form_data.password, user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    access_token = create_access_token(
        data={"sub": user.username},
        expires_minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    refresh_token = create_refresh_token(
        data={"sub": user.username},
        expires_days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )

    # 🔑 STORE REFRESH TOKEN IN DB
    db_token = RefreshTokenDB(
        token=refresh_token,
        user_id=user.id
    )

    db.add(db_token)
    db.commit()          # ✅ THIS IS CRITICAL
    db.refresh(db_token)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }



# =========================
# REFRESH TOKEN
# =========================
@router.post("/refresh")
def refresh_access_token(
    refresh_token: str,
    db: Session = Depends(get_db)
):
    token_row = db.query(RefreshTokenDB).filter(
        RefreshTokenDB.token == refresh_token,
        RefreshTokenDB.is_revoked == False
    ).first()

    if not token_row:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    # revoke old token
    token_row.is_revoked = True

    payload = jwt.decode(
        refresh_token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM]
    )
    username = payload.get("sub")

    new_access = create_access_token(
        data={"sub": username},
        expires_minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    new_refresh = create_refresh_token(
        data={"sub": username},
        expires_days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )

    db.add(
        RefreshTokenDB(
            token=new_refresh,
            user_id=token_row.user_id
        )
    )
    db.commit()

    return {
        "access_token": new_access,
        "refresh_token": new_refresh
    }



# =========================
# CURRENT USER
# =========================
@router.get("/me")
def me(current_user=Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "role": current_user.role
    }
