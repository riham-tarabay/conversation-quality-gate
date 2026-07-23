import unittest

from conversation_quality_gate.engine import ReplyEngine
from conversation_quality_gate.models import DraftRequest


class ReplyEngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = ReplyEngine()

    def test_opt_out_is_suppressed(self) -> None:
        draft = self.engine.create_draft(DraftRequest("c1", "Please remove me"))
        self.assertEqual(draft.intent, "opt_out")
        self.assertEqual(draft.route, "suppress")
        self.assertEqual(draft.status, "needs_review")

    def test_booking_requests_timezone(self) -> None:
        draft = self.engine.create_draft(DraftRequest("c2", "Can we schedule a meeting?"))
        self.assertEqual(draft.route, "booking")
        self.assertIn("time zone", draft.text.lower())

    def test_unknown_message_requires_review(self) -> None:
        draft = self.engine.create_draft(DraftRequest("c3", "Thank you for the note"))
        self.assertEqual(draft.route, "human_review")

    def test_empty_message_has_risk_flag(self) -> None:
        draft = self.engine.create_draft(DraftRequest("c4", ""))
        self.assertIn("empty_inbound_message", draft.risk_flags)


if __name__ == "__main__":
    unittest.main()
