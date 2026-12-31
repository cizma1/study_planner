from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.security import read_token

# Use as a parameter type to reach the database: def endpoint(db: DbSession)
DbSession = Annotated[Session, Depends(get_db)]

bearer = HTTPBearer(auto_error=False, description="The access_token returned by /api/auth/login")


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    db: DbSession,
) -> User:
    token = read_token(credentials.credentials) if credentials else None
    user = db.get(User, token.user_id) if token else None
    # Logging out increases the user's token_version, which makes older tokens fail here.
    if user is None or user.token_version != token.token_version:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Not logged in",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


# Use as a parameter type to protect an endpoint: def endpoint(user: CurrentUser)
CurrentUser = Annotated[User, Depends(get_current_user)]
