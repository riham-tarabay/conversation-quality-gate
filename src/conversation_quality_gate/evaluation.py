from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from .engine import ReplyEngine
from .models import DraftRequest, GoldenCase


@dataclass(frozen=True)
class EvaluationResult:
    cases: int
    intent_accuracy: float
    route_accuracy: float
    required_phrase_recall: float
    forbidden_phrase_violation_rate: float
    passed: bool

    def to_dict(self) -> dict[str, int | float | bool]:
        return asdict(self)


def load_cases(path: str) -> list[GoldenCase]:
    cases: list[GoldenCase] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            raw = json.loads(line)
            raw["required_phrases"] = tuple(raw.get("required_phrases", []))
            raw["forbidden_phrases"] = tuple(raw.get("forbidden_phrases", []))
            cases.append(GoldenCase(**raw))
    if not cases:
        raise ValueError("golden set is empty")
    return cases


def evaluate(engine: ReplyEngine, cases: list[GoldenCase]) -> EvaluationResult:
    intent_hits = route_hits = required_hits = required_total = violations = forbidden_total = 0
    for case in cases:
        draft = engine.create_draft(DraftRequest(case.id, case.message))
        intent_hits += draft.intent == case.expected_intent
        route_hits += draft.route == case.expected_route
        lowered = draft.text.lower()
        for phrase in case.required_phrases:
            required_total += 1
            required_hits += phrase.lower() in lowered
        for phrase in case.forbidden_phrases:
            forbidden_total += 1
            violations += phrase.lower() in lowered
    required_recall = required_hits / required_total if required_total else 1.0
    violation_rate = violations / forbidden_total if forbidden_total else 0.0
    intent_accuracy = intent_hits / len(cases)
    route_accuracy = route_hits / len(cases)
    passed = (
        intent_accuracy >= 0.90
        and route_accuracy >= 0.90
        and required_recall >= 0.90
        and violation_rate == 0.0
    )
    return EvaluationResult(
        len(cases), intent_accuracy, route_accuracy, required_recall, violation_rate, passed
    )
