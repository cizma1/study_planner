from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.config import settings

TOKEN_LIFETIME = timedelta(hours=24)
ALGORITHM = "HS256"

_password_hash = PasswordHash.recommended()  # Argon2


def hash_password(password: str) -> str:
    return _password_hash.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return _password_hash.verify(password, password_hash)


@dataclass(frozen=True)
class TokenData:
    user_id: int
    token_version: int


def create_token(user_id: int, token_version: int) -> str:
    now = datetime.now(UTC)
    payload = {"sub": str(user_id), "ver": token_version, "iat": now, "exp": now + TOKEN_LIFETIME}
    return jwt.encode(payload, settings.secret_key.get_secret_value(), algorithm=ALGORITHM)


def read_token(token: str) -> TokenData | None:
    """Return the token's data, or None if the token cannot be trusted."""
    try:
        payload = jwt.decode(
            token,
            settings.secret_key.get_secret_value(),
            algorithms=[ALGORITHM],
            options={"require": ["sub", "ver", "exp"]},
        )
        return TokenData(user_id=int(payload["sub"]), token_version=int(payload["ver"]))
    except (jwt.InvalidTokenError, TypeError, ValueError):
        return None
