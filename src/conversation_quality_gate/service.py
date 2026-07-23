from __future__ import annotations

from .engine import ReplyEngine
from .models import Draft, DraftRequest, utc_now
from .store import DraftStore


class QualityGateService:
    def __init__(self, store: DraftStore, engine: ReplyEngine | None = None) -> None:
        self.store = store
        self.engine = engine or ReplyEngine()

    def draft(self, request: DraftRequest) -> Draft:
        if not request.conversation_id.strip():
            raise ValueError("conversation_id is required")
        if len(request.message) > 10_000:
            raise ValueError("message exceeds 10,000 characters")
        return self.store.save(self.engine.create_draft(request))

    def review(self, draft_id: str, decision: str, note: str | None = None) -> Draft | None:
        return self.store.review(draft_id, decision, note, utc_now())
