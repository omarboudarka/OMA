"""Behaviour every Authenticator adapter must have.

Subclass and provide the `auth` fixture, plus `valid_token` (a token for `USER_ID`) and
`expired_token` (a token for the same user that has expired).
"""

import pytest

from oma_core.ports.auth import Authenticator, Unauthenticated

USER_ID = "contract-user"


class AuthenticatorContract:
    @pytest.fixture
    def auth(self) -> Authenticator:
        raise NotImplementedError("subclasses provide the adapter under test")

    @pytest.fixture
    def valid_token(self) -> str:
        raise NotImplementedError("subclasses provide a valid token for USER_ID")

    @pytest.fixture
    def expired_token(self) -> str:
        raise NotImplementedError("subclasses provide an expired token for USER_ID")

    async def test_a_valid_token_identifies_the_user(
        self, auth: Authenticator, valid_token: str
    ) -> None:
        principal = await auth.authenticate(valid_token)

        assert principal.user_id == USER_ID

    async def test_an_expired_token_is_rejected(
        self, auth: Authenticator, expired_token: str
    ) -> None:
        with pytest.raises(Unauthenticated):
            await auth.authenticate(expired_token)

    @pytest.mark.parametrize("token", ["", "not-a-token", "a.b.c"])
    async def test_a_malformed_token_is_rejected(self, auth: Authenticator, token: str) -> None:
        with pytest.raises(Unauthenticated):
            await auth.authenticate(token)
