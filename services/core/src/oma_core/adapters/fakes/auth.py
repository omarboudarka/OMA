from secrets import token_hex

from oma_core.ports.auth import Principal, Unauthenticated


class FakeAuthenticator:
    """Accepts tokens it issued itself until they are expired."""

    def __init__(self) -> None:
        self._tokens: dict[str, Principal] = {}

    def issue(self, user_id: str, *, email: str | None = None) -> str:
        token = self.forge(user_id)
        self._tokens[token] = Principal(user_id=user_id, email=email)
        return token

    def forge(self, user_id: str) -> str:
        """A token shaped like an issued one, which this authenticator never issued."""
        return f"fake-{user_id}-{token_hex(8)}"

    def expire(self, token: str) -> None:
        self._tokens.pop(token, None)

    async def authenticate(self, token: str) -> Principal:
        try:
            return self._tokens[token]
        except KeyError:
            raise Unauthenticated("invalid or expired token") from None
