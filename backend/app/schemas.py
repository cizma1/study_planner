from datetime import UTC, date, datetime, timedelta
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, StringConstraints
from pydantic_core import PydanticCustomError

from app.models import DEFAULT_TAG_COLOR, TASK_STATUSES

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


def refuse_null_characters(text: str) -> str:
    if "\0" in text:
        raise PydanticCustomError("null_character", "Text cannot contain null characters")
    return text


# PostgreSQL cannot store a null character, or an ID above this one.
NoNullCharacters = AfterValidator(refuse_null_characters)
RecordId = Annotated[int, Field(ge=1, le=2**31 - 1)]

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100), NoNullCharacters]
# Blank means no professor.
Professor = Annotated[
    Annotated[str, StringConstraints(strip_whitespace=True, max_length=100), NoNullCharacters] | None,
    AfterValidator(lambda professor: professor or None),
]


class RequestBody(BaseModel):
    """Refuses unknown fields, so a typo never looks like a successful edit."""

    model_config = ConfigDict(extra="forbid")


# In the Update classes every field can be left out, and the routers save only the ones sent.
# Defaults are not validated, so "name: Name = None" can be left out but refuses null.


class SubjectCreate(RequestBody):
    name: Name
    professor: Professor = None
    exam_date: date | None = None


class SubjectUpdate(RequestBody):
    name: Name = None
    professor: Professor = None
    exam_date: date | None = None


class SubjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    professor: str | None
    exam_date: date | None
    created_at: datetime


Color = Annotated[str, Field(pattern=r"^#[0-9A-Fa-f]{6}$", examples=[DEFAULT_TAG_COLOR])]


class TagCreate(RequestBody):
    name: Name
    color: Color = DEFAULT_TAG_COLOR


class TagUpdate(RequestBody):
    name: Name = None
    color: Color = None


class TagResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    color: str
    created_at: datetime


Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200), NoNullCharacters]
Notes = Annotated[str, StringConstraints(max_length=10_000), NoNullCharacters]
TaskStatus = Literal[TASK_STATUSES]


class TaskCreate(RequestBody):
    title: Title
    subject_id: RecordId
    due_date: date | None = None
    notes: Notes | None = None
    status: TaskStatus = "pending"
    tag_ids: list[RecordId] = []


class TaskUpdate(RequestBody):
    title: Title = None
    subject_id: RecordId = None
    due_date: date | None = None
    notes: Notes | None = None
    status: TaskStatus = None
    tag_ids: list[RecordId] = None


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    subject: SubjectResponse
    due_date: date | None
    notes: str | None
    status: TaskStatus
    tags: list[TagResponse]
    created_at: datetime
    updated_at: datetime


def refuse_future_date(day: date) -> date:
    # It may already be tomorrow where the student is.
    if day > datetime.now(UTC).date() + timedelta(days=1):
        raise PydanticCustomError("future_date", "Date cannot be in the future")
    return day


class StudySessionCreate(RequestBody):
    studied_on: Annotated[date, AfterValidator(refuse_future_date)]
    minutes: Annotated[int, Field(ge=1, le=24 * 60)]


class StudySessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    task_id: int
    studied_on: date
    minutes: int
    created_at: datetime
