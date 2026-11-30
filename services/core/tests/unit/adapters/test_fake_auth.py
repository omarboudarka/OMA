import pytest

from oma_core.adapters.fakes.auth import FakeAuthenticator
from oma_core.ports.auth import Authenticator
from tests.contracts.auth_contract import USER_ID, AuthenticatorContract


class TestFakeAuthenticator(AuthenticatorContract):
    @pytest.fixture
    def fake(self) -> FakeAuthenticator:
        return FakeAuthenticator()

    @pytest.fixture
    def auth(self, fake: FakeAuthenticator) -> Authenticator:
        return fake

    @pytest.fixture
    def valid_token(self, fake: FakeAuthenticator) -> str:
        return fake.issue(USER_ID)

    @pytest.fixture
    def expired_token(self, fake: FakeAuthenticator) -> str:
        token = fake.issue(USER_ID)
        fake.expire(token)
        return token

    @pytest.fixture
    def forged_token(self, fake: FakeAuthenticator) -> str:
        return fake.forge(USER_ID)


async def test_the_principal_carries_the_email_given_at_issue() -> None:
    fake = FakeAuthenticator()
    token = fake.issue("u1", email="student@example.com")

    principal = await fake.authenticate(token)

    assert principal.email == "student@example.com"
