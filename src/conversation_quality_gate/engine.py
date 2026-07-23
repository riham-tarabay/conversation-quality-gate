from __future__ import annotations

import re
import uuid

from .models import Draft, DraftRequest

INTENT_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("opt_out", ("unsubscribe", "stop messaging", "remove me", "not interested")),
    ("booking", ("book", "calendar", "schedule", "meeting", "available")),
    ("question", ("?", "how", "what", "when", "where", "why")),
    ("positive", ("interested", "sounds good", "let's talk", "yes")),
)

SENSITIVE_PATTERNS = (
    re.compile(r"\bguarantee(?:d)?\b", re.I),
    re.compile(r"\bconfidential\b", re.I),
    re.compile(r"\bwire\s+money\b", re.I),
)


class ReplyEngine:
    """Deterministic baseline behind a replaceable generation interface."""

    def classify_intent(self, message: str) -> str:
        lowered = message.lower().strip()
        for intent, markers in INTENT_RULES:
            if any(marker in lowered for marker in markers):
                return intent
        return "other"

    @staticmethod
    def route_for(intent: str) -> str:
        return {
            "opt_out": "suppress",
            "booking": "booking",
            "positive": "nurture",
            "question": "human_review",
            "other": "human_review",
        }[intent]

    @staticmethod
    def compose(intent: str, contact_name: str | None) -> str:
        hello = f"Hi {contact_name}," if contact_name else "Hi,"
        templates = {
            "opt_out": f"{hello} understood. We will stop further outreach.",
            "booking": f"{hello} thanks for your interest. Please share a suitable time and time zone, and our team will confirm the meeting.",
            "positive": f"{hello} thank you for the positive reply. A team member will review the context and follow up with the most relevant next step.",
            "question": f"{hello} thank you for the question. A team member will review it and reply with the relevant details.",
            "other": f"{hello} thank you for your reply. A team member will review the conversation and follow up shortly.",
        }
        return templates[intent]

    def create_draft(self, request: DraftRequest) -> Draft:
        intent = self.classify_intent(request.message)
        route = self.route_for(intent)
        text = self.compose(intent, request.contact_name)
        risk_flags = [pattern.pattern for pattern in SENSITIVE_PATTERNS if pattern.search(text)]
        if not request.message.strip():
            risk_flags.append("empty_inbound_message")
        return Draft(
            id=str(uuid.uuid4()),
            conversation_id=request.conversation_id,
            inbound_message=request.message,
            intent=intent,
            route=route,
            text=text,
            risk_flags=risk_flags,
        )
