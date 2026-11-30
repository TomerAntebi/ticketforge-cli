from typing import Optional

import requests

from ticketforge.client.transport.api_transport import DEFAULT_TIMEOUT_SECONDS, ApiTransport
from ticketforge.types.api_models import CustomField


class CustomFieldClient:
    """Custom field endpoints of TicketForge. Knows paths and payloads; transport handles HTTP."""

    _CUSTOM_FIELDS_PATH = "/api/tforge/custom-fields"
    _CUSTOM_FIELD_PATH = "/api/tforge/custom-fields/{id}"

    _NAME_FIELD = "name"
    _LABEL_FIELD = "label"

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
        response = self._transport.get(self._CUSTOM_FIELDS_PATH)
        return tuple(CustomField.from_payload(item) for item in response.json()["customFields"])

    def create_custom_field(self, name: str, label: str) -> CustomField:
        body: dict[str, object] = {self._NAME_FIELD: name, self._LABEL_FIELD: label}
        response = self._transport.post(self._CUSTOM_FIELDS_PATH, body)
        return self._parse_custom_field(response)

    def update_custom_field(self, custom_field_id: str, label: str) -> CustomField:
        body: dict[str, object] = {self._LABEL_FIELD: label}
        response = self._transport.put(self._CUSTOM_FIELD_PATH.format(id=custom_field_id), body)
        return self._parse_custom_field(response)

    def delete_custom_field(self, custom_field_id: str) -> None:
        self._transport.delete(self._CUSTOM_FIELD_PATH.format(id=custom_field_id))

    @staticmethod
    def _parse_custom_field(response: requests.Response) -> CustomField:
        return CustomField.from_payload(response.json()["customField"])
