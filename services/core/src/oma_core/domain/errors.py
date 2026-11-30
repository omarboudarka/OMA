"""Errors shared across the core. Ports raise these so callers never see vendor exceptions."""


class OmaError(Exception):
    """Base class for every error the core raises on purpose."""


class NotFound(OmaError):
    """The requested item does not exist."""
