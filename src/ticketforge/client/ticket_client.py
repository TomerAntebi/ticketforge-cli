from typing import Mapping, Optional, Sequence

import requests

from ticketforge.client.transport.api_transport import DEFAULT_TIMEOUT_SECONDS, ApiTransport
from ticketforge.types.api_models import Ticket, TicketPage, TicketStage


class TicketClient:
    """Ticket endpoints of TicketForge. Knows paths and payloads; transport handles HTTP."""

    _LIST_MINE_PATH = "/api/tforge/workitems/mine"
    _PUBLISH_PATH = "/api/tforge/workitem/publish"
    _WORKITEM_PATH = "/api/tforge/workitem/{ref}"

    _LIMIT_FIELD = "limit"
    _CURSOR_FIELD = "cursor"
    _TITLE_FIELD = "title"
    _DESCRIPTION_FIELD = "description"
    _STAGE_FIELD = "stage"
    _DEPENDS_ON_FIELD = "dependsOn"
    _CUSTOM_FIELDS_FIELD = "customFields"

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

    def fetch_ticket_page(
        self,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
    ) -> TicketPage:
        query: dict[str, object] = {}
        if limit is not None:
            query[self._LIMIT_FIELD] = limit
        if cursor is not None:
            query[self._CURSOR_FIELD] = cursor
        response = self._transport.get(self._LIST_MINE_PATH, query)
        payload = response.json()
        pagination = payload["pagination"]
        return TicketPage(
            tickets=tuple(Ticket.from_payload(item) for item in payload["workitems"]),
            limit=pagination[self._LIMIT_FIELD],
            has_more=pagination["hasMore"],
            next_cursor=pagination.get("nextCursor"),
        )

    def get_ticket(self, ref: str) -> Ticket:
        response = self._transport.get(self._WORKITEM_PATH.format(ref=ref))
        return self._parse_ticket(response)

    def create_ticket(
        self,
        title: str,
        description: Optional[str] = None,
        depends_on: Sequence[str] = (),
        custom_fields: Optional[Mapping[str, str]] = None,
    ) -> Ticket:
        body: dict[str, object] = {self._TITLE_FIELD: title}
        if description is not None:
            body[self._DESCRIPTION_FIELD] = description
        if depends_on:
            body[self._DEPENDS_ON_FIELD] = list(depends_on)
        if custom_fields:
            body[self._CUSTOM_FIELDS_FIELD] = dict(custom_fields)
        response = self._transport.post(self._PUBLISH_PATH, body)
        return self._parse_ticket(response)

    def update_ticket(
        self,
        ref: str,
        title: str,
        description: Optional[str],
        stage: TicketStage,
        depends_on: Sequence[str] = (),
        custom_fields: Optional[Mapping[str, str]] = None,
    ) -> Ticket:
        # The API replaces the whole set: omitted or empty custom fields erase every value.
        body: dict[str, object] = {
            self._TITLE_FIELD: title,
            self._DESCRIPTION_FIELD: description,
            self._STAGE_FIELD: stage.value,
            self._DEPENDS_ON_FIELD: list(depends_on),
            self._CUSTOM_FIELDS_FIELD: dict(custom_fields or {}),
        }
        response = self._transport.put(self._WORKITEM_PATH.format(ref=ref), body)
        return self._parse_ticket(response)

    @staticmethod
    def _parse_ticket(response: requests.Response) -> Ticket:
        return Ticket.from_payload(response.json()["workitem"])
