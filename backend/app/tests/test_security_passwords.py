from __future__ import annotations

import asyncio
from types import SimpleNamespace

from app.core.security import hash_password, is_password_hash, verify_password
from app.services.authentication_service import AuthenticationService


class _FakeResult:
    def __init__(self, user):
        self._user = user

    def scalar_one_or_none(self):
        return self._user


class _FakeSession:
    def __init__(self, user):
        self.user = user
        self.commit_count = 0

    async def execute(self, _query):
        return _FakeResult(self.user)

    async def commit(self):
        self.commit_count += 1


def test_hash_password_round_trip():
    hashed = hash_password("super-secret")

    assert hashed != "super-secret"
    assert is_password_hash(hashed) is True
    assert verify_password("super-secret", hashed) is True
    assert verify_password("wrong-secret", hashed) is False


def test_hash_password_uses_random_salt():
    first = hash_password("same-password")
    second = hash_password("same-password")

    assert first != second


def test_login_upgrades_legacy_plaintext_password():
    user = SimpleNamespace(
        username="legacy-user",
        password_hash="plain-password",
        role="user",
        is_active=True,
    )
    session = _FakeSession(user)
    service = AuthenticationService.__new__(AuthenticationService)

    result = asyncio.run(
        AuthenticationService.login_user(
            service,
            session=session,
            username="legacy-user",
            password="plain-password",
        )
    )

    assert result["success"] is True
    assert session.commit_count == 1
    assert user.password_hash != "plain-password"
    assert is_password_hash(user.password_hash) is True
    assert verify_password("plain-password", user.password_hash) is True
