from datetime import datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field
from pydantic_core import PydanticCustomError

# Each rule for a new password: code, message, and the check it must pass.
PASSWORD_RULES = (
    ("length", "8 to 128 characters", lambda p: 8 <= len(p) <= 128),
    ("uppercase", "At least one uppercase letter", lambda p: any(c.isupper() for c in p)),
    ("lowercase", "At least one lowercase letter", lambda p: any(c.islower() for c in p)),
    ("number", "At least one number", lambda p: any(c.isdigit() for c in p)),
    (
        "special",
        "At least one special character",
        lambda p: any(not c.isalnum() and not c.isspace() for c in p),
    ),
)


def check_password_rules(password: str) -> str:
    failed = [{"code": code, "message": message} for code, message, passes in PASSWORD_RULES if not passes(password)]
    if failed:
        raise PydanticCustomError("password_rules", "Password does not meet the rules", {"failed": failed})
    return password


Email = Annotated[EmailStr, AfterValidator(str.lower)]


class RegisterRequest(BaseModel):
    email: Email
    password: Annotated[str, AfterValidator(check_password_rules)]


class LoginRequest(BaseModel):
    email: Email
    # No password rules here: accounts that predate them must still be able to log in.
    password: Annotated[str, Field(min_length=1)]


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    created_at: datetime
