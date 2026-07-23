from __future__ import annotations

import hmac
import json
import logging
import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from .models import DraftRequest
from .service import QualityGateService
from .store import DraftStore

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(message)s")
LOGGER = logging.getLogger("conversation-quality-gate")
SERVICE = QualityGateService(DraftStore(os.getenv("DATABASE_PATH", "data/quality_gate.db")))


class Handler(BaseHTTPRequestHandler):
    server_version = "ConversationQualityGate/1.0"

    def _json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def _authorized(self) -> bool:
        expected = os.getenv("APP_API_KEY", "")
        if not expected:
            return True
        supplied = self.headers.get("Authorization", "").removeprefix("Bearer ")
        return hmac.compare_digest(expected, supplied)

    def _body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length > 1_000_000:
            raise ValueError("request body too large")
        return json.loads(self.rfile.read(length) or b"{}")

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/health":
            self._json(HTTPStatus.OK, {"status": "healthy", "version": "1.0.0"})
            return
        if not self._authorized():
            self._json(HTTPStatus.UNAUTHORIZED, {"error": "unauthorized"})
            return
        if path.startswith("/v1/drafts/"):
            draft = SERVICE.store.get(path.rsplit("/", 1)[-1])
            if draft:
                self._json(HTTPStatus.OK, draft.to_dict())
            else:
                self._json(HTTPStatus.NOT_FOUND, {"error": "not_found"})
            return
        self._json(HTTPStatus.NOT_FOUND, {"error": "not_found"})

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        if not self._authorized():
            self._json(HTTPStatus.UNAUTHORIZED, {"error": "unauthorized"})
            return
        try:
            payload = self._body()
            if path == "/v1/drafts":
                draft = SERVICE.draft(
                    DraftRequest(
                        conversation_id=str(payload.get("conversation_id", "")),
                        message=str(payload.get("message", "")),
                        contact_name=payload.get("contact_name"),
                    )
                )
                LOGGER.info("draft_created id=%s route=%s", draft.id, draft.route)
                self._json(HTTPStatus.CREATED, draft.to_dict())
                return
            if path.startswith("/v1/drafts/") and path.endswith("/review"):
                draft_id = path.split("/")[3]
                draft = SERVICE.review(
                    draft_id, str(payload.get("decision", "")), payload.get("note")
                )
                if draft:
                    self._json(HTTPStatus.OK, draft.to_dict())
                else:
                    self._json(HTTPStatus.NOT_FOUND, {"error": "not_found"})
                return
            self._json(HTTPStatus.NOT_FOUND, {"error": "not_found"})
        except (ValueError, json.JSONDecodeError) as error:
            self._json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
        except Exception:
            LOGGER.exception("request_failed")
            self._json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "internal_server_error"})

    def log_message(self, format: str, *args: object) -> None:
        LOGGER.info("http " + format, *args)


def run() -> None:
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8080"))
    server = ThreadingHTTPServer((host, port), Handler)
    LOGGER.info("server_started host=%s port=%s", host, port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()


if __name__ == "__main__":
    run()
