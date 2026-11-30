"""Behaviour every Authenticator adapter must have.

Subclass and provide the `auth` fixture, plus three tokens for `USER_ID`:
- `valid_token`: a token the adapter must accept
- `expired_token`: correctly signed, but expired
- `forged_token`: well formed and unexpired, but not signed by the trusted issuer (for a
  JWT adapter: signed with another key, or with a tampered payload)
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

    @pytest.fixture
    def forged_token(self) -> str:
        raise NotImplementedError("subclasses provide a well-formed, wrongly signed token")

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

    async def test_a_forged_token_is_rejected(self, auth: Authenticator, forged_token: str) -> None:
        with pytest.raises(Unauthenticated):
            await auth.authenticate(forged_token)

    @pytest.mark.parametrize("token", ["", "not-a-token", "a.b.c"])
    async def test_a_malformed_token_is_rejected(self, auth: Authenticator, token: str) -> None:
        with pytest.raises(Unauthenticated):
            await auth.authenticate(token)
