from ticketforge.client.custom_field_client import CustomFieldClient
from ticketforge.types.api_models import CustomField
from ticketforge.types.errors import TicketValidationError


class CustomFieldService:
    """Custom field business rules. No HTTP, no printing, no argument parsing."""

    def __init__(self, custom_field_client: CustomFieldClient) -> None:
        self._custom_field_client = custom_field_client

    def list_custom_fields(self) -> tuple[CustomField, ...]:
        return self._custom_field_client.list_custom_fields()

    def create_custom_field(self, name: str, label: str) -> CustomField:
        trimmed_name = name.strip()
        trimmed_label = label.strip()
        if not trimmed_name or not trimmed_label:
            raise TicketValidationError("Custom field name and label cannot be empty.")
        return self._custom_field_client.create_custom_field(trimmed_name, trimmed_label)

    def update_custom_field(self, custom_field_id: str, label: str) -> CustomField:
        trimmed_id = custom_field_id.strip()
        trimmed_label = label.strip()
        if not trimmed_id:
            raise TicketValidationError("Custom field id cannot be empty.")
        if not trimmed_label:
            raise TicketValidationError("Custom field label cannot be empty.")
        return self._custom_field_client.update_custom_field(trimmed_id, trimmed_label)

    def delete_custom_field(self, custom_field_id: str) -> None:
        trimmed_id = custom_field_id.strip()
        if not trimmed_id:
            raise TicketValidationError("Custom field id cannot be empty.")
        self._custom_field_client.delete_custom_field(trimmed_id)
