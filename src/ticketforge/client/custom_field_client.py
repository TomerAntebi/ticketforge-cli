from typing import Optional, cast

import requests

from ticketforge.client.transport.api_transport import DEFAULT_TIMEOUT_SECONDS, ApiTransport
from ticketforge.types.api_models import (
    CustomField,
    CustomFieldEnvelopePayload,
    CustomFieldListPayload,
)


class CustomFieldClient:
    """Custom field endpoints of TicketForge. Knows paths and payloads; transport handles HTTP."""

    _CUSTOM_FIELDS_PATH = "/api/tforge/custom-fields"
    _CUSTOM_FIELD_PATH = "/api/tforge/custom-fields/{id}"

    def __init__(
        self,
        base_url: str,
        username: str,
        password: str,
        session: Optional[requests.Session] = None,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
    ) -> None:
        self._transport = ApiTransport(
            base_url, session, timeout_seconds, auth=(username, password)
        )

    def list_custom_fields(self) -> tuple[CustomField, ...]:
        response = self._transport.request_with_retry("GET", self._CUSTOM_FIELDS_PATH)
        payload = cast(CustomFieldListPayload, response.json())
        return tuple(CustomField.from_payload(item) for item in payload["customFields"])

    def create_custom_field(self, name: str, label: str) -> CustomField:
        response = self._transport.request_with_retry(
            "POST", self._CUSTOM_FIELDS_PATH, {"name": name, "label": label}
        )
        return self._parse_custom_field(response)

    def update_custom_field(self, custom_field_id: str, label: str) -> CustomField:
        response = self._transport.request_with_retry(
            "PUT", self._CUSTOM_FIELD_PATH.format(id=custom_field_id), {"label": label}
        )
        return self._parse_custom_field(response)

    def delete_custom_field(self, custom_field_id: str) -> None:
        # The {"success": true} body carries no information; failures already raise.
        self._transport.request_with_retry(
            "DELETE", self._CUSTOM_FIELD_PATH.format(id=custom_field_id)
        )

    @staticmethod
    def _parse_custom_field(response: requests.Response) -> CustomField:
        payload = cast(CustomFieldEnvelopePayload, response.json())
        return CustomField.from_payload(payload["customField"])
