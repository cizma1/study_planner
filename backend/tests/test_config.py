import pytest
from pydantic import ValidationError

from app.config import Settings


@pytest.fixture(autouse=True)
def required_settings(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://user@localhost/db")


def test_valid_secret_key_is_accepted_and_hidden(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "k" * 32)
    settings = Settings(_env_file=None)

    assert settings.secret_key.get_secret_value() == "k" * 32
    assert "k" * 32 not in repr(settings)


def test_missing_secret_key_is_refused(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)

    with pytest.raises(ValidationError, match="secret_key"):
        Settings(_env_file=None)


@pytest.mark.parametrize("key", ["", "replace-me", "k" * 31])
def test_short_secret_key_is_refused_without_showing_it(monkeypatch, key):
    monkeypatch.setenv("SECRET_KEY", key)

    with pytest.raises(ValidationError, match="secret_key") as error:
        Settings(_env_file=None)
    assert not key or key not in str(error.value)
