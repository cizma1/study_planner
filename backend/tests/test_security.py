from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.config import settings
from app.security import TOKEN_LIFETIME, TokenData, create_token, read_token

KEY = settings.secret_key.get_secret_value()


def encode(key=KEY, algorithm="HS256", **changes):
    payload = {"sub": "7", "ver": 2, "exp": datetime.now(UTC) + timedelta(hours=1)} | changes
    payload = {name: value for name, value in payload.items() if value is not None}
    return jwt.encode(payload, key, algorithm=algorithm)


def test_token_round_trip():
    assert read_token(create_token(7, 2)) == TokenData(user_id=7, token_version=2)


def test_token_lasts_24_hours():
    payload = jwt.decode(create_token(7, 2), KEY, algorithms=["HS256"])

    assert TOKEN_LIFETIME == timedelta(hours=24)
    assert payload["exp"] - payload["iat"] == 24 * 60 * 60


def test_valid_custom_token_is_accepted():
    # Proves the refused tokens below fail only because of their one change.
    assert read_token(encode()) == TokenData(user_id=7, token_version=2)


@pytest.mark.parametrize(
    "token",
    [
        "",
        "not-a-token",
        encode(exp=datetime.now(UTC) - timedelta(seconds=1)),
        encode(key="another-key-that-is-long-enough-for-hs256"),
        encode(key="", algorithm="none"),
        encode(exp=None),
        encode(sub=None),
        encode(ver=None),
        encode(sub="abc"),
        encode(ver="abc"),
    ],
    ids=["empty", "malformed", "expired", "other-key", "unsigned", "no-exp", "no-sub", "no-ver", "bad-sub", "bad-ver"],
)
def test_untrusted_token_is_refused(token):
    assert read_token(token) is None
