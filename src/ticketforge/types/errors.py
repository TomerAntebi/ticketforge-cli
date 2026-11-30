from datetime import datetime
from typing import Optional


class TicketForgeError(Exception):
    """Base class so callers can catch every TicketForge failure at once."""


class ConfigurationError(TicketForgeError):
    """Settings are missing or unreadable; the user must run `setup`."""


class TicketForgeConnectionError(TicketForgeError):
    """The request never reached the API (network down, timeout, DNS)."""


class TicketValidationError(TicketForgeError):
    """The API rejected the request input (bad body, bad cursor, missing fields)."""


class RateLimitError(TicketForgeError):
    """Too many requests (HTTP 429).

    `retry_after_seconds` comes from the Retry-After header and `reset_at` from
    x-ratelimit-reset, so callers can decide whether waiting is worthwhile.
    """

    def __init__(
        self,
        message: str,
        reset_at: Optional[datetime] = None,
        retry_after_seconds: Optional[int] = None,
    ) -> None:
        super().__init__(message)
        self.reset_at = reset_at
        self.retry_after_seconds = retry_after_seconds


class TicketForgeApiError(TicketForgeError):
    """Any non-success response without a dedicated type.

    `error_code` is the API's `err` value (for example "not_found", "user_exists",
    "duplicate", "unauthorized"). The API reports most failures as HTTP 400, so the
    code, not the status, tells them apart. It is None when the body had no code.
    """

    def __init__(self, message: str, status_code: int, error_code: Optional[str] = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.error_code = error_code
