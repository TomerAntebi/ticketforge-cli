from typing import Optional

import requests

from ticketforge.client.transport.api_transport import DEFAULT_TIMEOUT_SECONDS, ApiTransport


class AccountClient:
    """Unauthenticated calls: registration happens before credentials exist."""

    _REGISTER_PATH = "/api/tforge/user/register"

    _USERNAME_FIELD = "username"
    _PASSWORD_FIELD = "password"

    def __init__(
        self,
        base_url: str,
        session: Optional[requests.Session] = None,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
    ) -> None:
        self._transport = ApiTransport(base_url, session, timeout_seconds)

    def register_user(self, username: str, password: str) -> None:
        body: dict[str, object] = {self._USERNAME_FIELD: username, self._PASSWORD_FIELD: password}
        self._transport.post(self._REGISTER_PATH, body)
