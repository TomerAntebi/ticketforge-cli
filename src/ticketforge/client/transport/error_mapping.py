from typing import Optional

import requests

from ticketforge.types.errors import (
    RateLimitError,
    TicketForgeApiError,
    TicketValidationError,
)

# The API reports most failures as HTTP 400 and distinguishes them only by the
# `err` code in the JSON body, so status codes alone cannot be trusted.
VALIDATION_ERROR_CODES = frozenset({"invalid_input", "missing_fields", "invalid_cursor"})
RATE_LIMIT_ERROR_CODE = "rate_limit_exceeded"


def raise_for_api_error(response: requests.Response) -> None:
    """Translate HTTP failures into domain errors, shared by every API client."""
    if response.ok:
        return
    status = response.status_code
    error_code, message = _read_error_body(response)

    if status == 429 or error_code == RATE_LIMIT_ERROR_CODE:
        raise RateLimitError(message, retry_after_seconds=_read_retry_after(response))
    if error_code in VALIDATION_ERROR_CODES:
        raise TicketValidationError(message)
    raise TicketForgeApiError(message, status, error_code)


def _read_error_body(response: requests.Response) -> tuple[Optional[str], str]:
    """Return (err code, human message); fall back to raw text for non-JSON bodies."""
    fallback_message = f"HTTP {response.status_code}: {response.text[:200]}"
    try:
        body = response.json()
    except ValueError:
        body = None
    if not isinstance(body, dict):
        return None, fallback_message
    error_code, message = body.get("err"), body.get("message")
    return (
        error_code if isinstance(error_code, str) else None,
        message if isinstance(message, str) else fallback_message,
    )


def _read_retry_after(response: requests.Response) -> Optional[int]:
    retry_after_header = response.headers.get("retry-after")
    return int(retry_after_header) if retry_after_header and retry_after_header.isdigit() else None
