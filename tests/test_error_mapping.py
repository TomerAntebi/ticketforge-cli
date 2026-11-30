import pytest

from tests.conftest import error_response, make_response
from ticketforge.client.transport.error_mapping import raise_for_api_error
from ticketforge.types.errors import (
    RateLimitError,
    TicketForgeApiError,
    TicketValidationError,
)


# --- Positive ---------------------------------------------------------------
def test_success_response_raises_nothing() -> None:
    raise_for_api_error(make_response(200, {"ok": True}))


# --- Negative: the API signals the failure type in the `err` code -----------
@pytest.mark.parametrize("error_code", ["invalid_input", "missing_fields", "invalid_cursor"])
def test_validation_codes_are_mapped_to_a_validation_error(error_code: str) -> None:
    with pytest.raises(TicketValidationError):
        raise_for_api_error(error_response(error_code))


@pytest.mark.parametrize("error_code", ["not_found", "user_exists", "duplicate", "unauthorized"])
def test_other_codes_become_an_api_error_that_keeps_the_code(error_code: str) -> None:
    with pytest.raises(TicketForgeApiError) as caught:
        raise_for_api_error(error_response(error_code))

    assert caught.value.error_code == error_code
    assert caught.value.status_code == 400


def test_error_message_comes_from_the_response_body() -> None:
    with pytest.raises(TicketForgeApiError, match="TF-99 does not exist"):
        raise_for_api_error(error_response("not_found", "TF-99 does not exist"))


def test_http_401_without_an_error_code_is_an_api_error_with_the_status() -> None:
    with pytest.raises(TicketForgeApiError) as caught:
        raise_for_api_error(make_response(401, text="nope"))

    assert caught.value.status_code == 401
    assert caught.value.error_code is None


def test_rate_limit_reads_retry_after_and_reset_headers() -> None:
    response = make_response(
        429,
        {"err": "rate_limit_exceeded", "message": "Slow down"},
        headers={"retry-after": "7", "x-ratelimit-reset": "2026-01-01T10:00:00Z"},
    )

    with pytest.raises(RateLimitError) as caught:
        raise_for_api_error(response)

    assert caught.value.retry_after_seconds == 7
    assert caught.value.reset_at is not None


def test_rate_limit_without_headers_has_no_wait_hint() -> None:
    with pytest.raises(RateLimitError) as caught:
        raise_for_api_error(make_response(429, text="too many"))

    assert caught.value.retry_after_seconds is None
    assert caught.value.reset_at is None


def test_unknown_server_error_keeps_the_status_code() -> None:
    with pytest.raises(TicketForgeApiError) as caught:
        raise_for_api_error(make_response(500, {"err": "boom", "message": "Server down"}))

    assert caught.value.status_code == 500


def test_non_json_error_body_falls_back_to_raw_text() -> None:
    with pytest.raises(TicketForgeApiError, match="HTTP 502: Bad Gateway"):
        raise_for_api_error(make_response(502, text="Bad Gateway"))
