from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import CurrentUser
from app.models import User
from app.schemas import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.security import create_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])

# Checked when the email is unknown, so that login takes about the same time either way.
UNKNOWN_USER_HASH = hash_password("no account has this password")


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
def register(data: RegisterRequest, db: Annotated[Session, Depends(get_db)]) -> User:
    user = User(email=data.email, password_hash=hash_password(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError as error:
        # The database decides, so two requests at the same moment cannot both succeed.
        db.rollback()
        if error.orig.diag.constraint_name != "uq_users_email":
            raise
        raise HTTPException(status.HTTP_409_CONFLICT, "This email is already registered") from None
    return user


@router.post("/login")
def login(data: LoginRequest, db: Annotated[Session, Depends(get_db)]) -> TokenResponse:
    user = db.scalar(select(User).where(User.email == data.email))
    password_matches = verify_password(data.password, user.password_hash if user else UNKNOWN_USER_HASH)
    if user is None or not password_matches:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Wrong email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenResponse(access_token=create_token(user.id, user.token_version))


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(user: CurrentUser, db: Annotated[Session, Depends(get_db)]) -> None:
    """End all of the user's sessions, on every device."""
    # The database does the counting, so logouts at the same moment cannot undo each other.
    db.execute(update(User).where(User.id == user.id).values(token_version=User.token_version + 1))
    db.commit()


@router.get("/me", response_model=UserResponse)
def get_me(user: CurrentUser) -> User:
    return user
