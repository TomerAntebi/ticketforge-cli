"""TicketForge data: the stage enum, raw API JSON shapes, and the objects the app uses."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Mapping, NotRequired, Optional, TypedDict


class TicketStage(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    REVIEW = "review"
    CLOSED = "closed"


def parse_timestamp(value: str) -> datetime:
    # The API returns a trailing "Z", which fromisoformat rejects before Python 3.11.
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


# Wire types: raw API JSON, used only for parsing. The API calls tickets "workitems".
class WorkItemPayload(TypedDict):
    ref: str
    title: str
    description: Optional[str]
    stage: str
    created: str
    updated: NotRequired[str]
    dependsOn: NotRequired[list[str]]
    customFields: NotRequired[dict[str, str]]


class WorkItemEnvelopePayload(TypedDict):
    workitem: WorkItemPayload


class CustomFieldPayload(TypedDict):
    id: str
    name: str
    label: str
    type: str
    created: str
    updated: str


class CustomFieldEnvelopePayload(TypedDict):
    customField: CustomFieldPayload


class CustomFieldListPayload(TypedDict):
    customFields: list[CustomFieldPayload]


class PaginationPayload(TypedDict):
    limit: int
    hasMore: bool
    nextCursor: NotRequired[str]


class WorkItemListPayload(TypedDict):
    workitems: list[WorkItemPayload]
    pagination: PaginationPayload


@dataclass(frozen=True)
class Ticket:
    ref: str
    title: str
    description: Optional[str]
    stage: TicketStage
    created: datetime
    updated: Optional[datetime] = None
    depends_on: tuple[str, ...] = field(default_factory=tuple)
    custom_fields: Mapping[str, str] = field(default_factory=dict)

    @classmethod
    def from_payload(cls, payload: WorkItemPayload) -> Ticket:
        updated_value = payload.get("updated")
        return cls(
            ref=payload["ref"],
            title=payload["title"],
            description=payload["description"],
            stage=TicketStage(payload["stage"]),
            created=parse_timestamp(payload["created"]),
            updated=parse_timestamp(updated_value) if updated_value else None,
            depends_on=tuple(payload.get("dependsOn", [])),
            custom_fields=dict(payload.get("customFields", {})),
        )


@dataclass(frozen=True)
class CustomField:
    id: str
    name: str
    label: str
    type: str
    created: datetime

    @classmethod
    def from_payload(cls, payload: CustomFieldPayload) -> CustomField:
        return cls(
            id=payload["id"],
            name=payload["name"],
            label=payload["label"],
            type=payload["type"],
            created=parse_timestamp(payload["created"]),
        )


@dataclass(frozen=True)
class TicketPage:
    tickets: tuple[Ticket, ...]
    limit: int
    has_more: bool
    next_cursor: Optional[str] = None
