from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from .models import Draft


class DraftStore:
    def __init__(self, path: str = "data/quality_gate.db") -> None:
        self.path = path
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS drafts (
                id TEXT PRIMARY KEY,
                conversation_id TEXT NOT NULL,
                inbound_message TEXT NOT NULL,
                intent TEXT NOT NULL,
                route TEXT NOT NULL,
                text TEXT NOT NULL,
                risk_flags TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                reviewed_at TEXT,
                reviewer_note TEXT
                )"""
            )

    def save(self, draft: Draft) -> Draft:
        record = draft.to_dict()
        record["risk_flags"] = json.dumps(record["risk_flags"])
        with self._connect() as connection:
            connection.execute(
                """INSERT INTO drafts VALUES (
                :id, :conversation_id, :inbound_message, :intent, :route, :text,
                :risk_flags, :status, :created_at, :reviewed_at, :reviewer_note
                )""",
                record,
            )
        return draft

    def get(self, draft_id: str) -> Draft | None:
        with self._connect() as connection:
            row = connection.execute("SELECT * FROM drafts WHERE id = ?", (draft_id,)).fetchone()
        if row is None:
            return None
        data = dict(row)
        data["risk_flags"] = json.loads(data["risk_flags"])
        return Draft(**data)

    def review(self, draft_id: str, status: str, note: str | None, reviewed_at: str) -> Draft | None:
        if status not in {"approved", "rejected", "edited"}:
            raise ValueError("status must be approved, rejected, or edited")
        with self._connect() as connection:
            cursor = connection.execute(
                "UPDATE drafts SET status = ?, reviewer_note = ?, reviewed_at = ? WHERE id = ?",
                (status, note, reviewed_at, draft_id),
            )
        return self.get(draft_id) if cursor.rowcount else None
