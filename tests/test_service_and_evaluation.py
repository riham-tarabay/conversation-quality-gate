import tempfile
import unittest
from pathlib import Path

from conversation_quality_gate.engine import ReplyEngine
from conversation_quality_gate.evaluation import evaluate, load_cases
from conversation_quality_gate.models import DraftRequest
from conversation_quality_gate.service import QualityGateService
from conversation_quality_gate.store import DraftStore

ROOT = Path(__file__).resolve().parents[1]


class ServiceTests(unittest.TestCase):
    def test_draft_persists_and_review_updates(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            service = QualityGateService(DraftStore(str(Path(directory) / "test.db")))
            draft = service.draft(DraftRequest("conversation-1", "I am available for a meeting"))
            self.assertIsNotNone(service.store.get(draft.id))
            reviewed = service.review(draft.id, "approved", "Checked by reviewer")
            self.assertEqual(reviewed.status, "approved")
            self.assertIsNotNone(reviewed.reviewed_at)

    def test_invalid_decision_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            service = QualityGateService(DraftStore(str(Path(directory) / "test.db")))
            draft = service.draft(DraftRequest("conversation-2", "Hello"))
            with self.assertRaises(ValueError):
                service.review(draft.id, "auto_send")

    def test_missing_conversation_id_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            service = QualityGateService(DraftStore(str(Path(directory) / "test.db")))
            with self.assertRaises(ValueError):
                service.draft(DraftRequest("", "Hello"))


class EvaluationTests(unittest.TestCase):
    def test_golden_set_passes(self) -> None:
        cases = load_cases(str(ROOT / "golden_sets" / "investor_replies.jsonl"))
        result = evaluate(ReplyEngine(), cases)
        self.assertEqual(result.cases, 10)
        self.assertTrue(result.passed)
        self.assertEqual(result.forbidden_phrase_violation_rate, 0.0)


if __name__ == "__main__":
    unittest.main()
