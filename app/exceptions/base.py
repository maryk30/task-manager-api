"""
Base class for custom application exceptions.

Distinct from Python's built-in Exception so a future exception handler
can catch every AppError subclass generically (translate it into some
HTTP response) without ever accidentally catching unrelated errors it
has no business translating.
"""


class AppError(Exception):
    status_code: int = 500
