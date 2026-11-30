"""Auth: turns a bearer token into the user it belongs to."""

from typing import Protocol

from pydantic import BaseModel

from oma_core.domain.errors import OmaError


class Unauthenticated(OmaError):
    """The token is missing, malformed, expired or revoked."""


class Principal(BaseModel):
    user_id: str
    email: str | None = None


class Authenticator(Protocol):
    async def authenticate(self, token: str) -> Principal:
        """Return the token's user. Raises `Unauthenticated` for any token that isn't valid."""
        ...
