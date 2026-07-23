from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class DraftRequest:
    conversation_id: str
    message: str
    contact_name: str | None = None


@dataclass
class Draft:
    id: str
    conversation_id: str
    inbound_message: str
    intent: str
    route: str
    text: str
    risk_flags: list[str] = field(default_factory=list)
    status: str = "needs_review"
    created_at: str = field(default_factory=utc_now)
    reviewed_at: str | None = None
    reviewer_note: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class GoldenCase:
    id: str
    message: str
    expected_intent: str
    expected_route: str
    required_phrases: tuple[str, ...] = ()
    forbidden_phrases: tuple[str, ...] = ()
