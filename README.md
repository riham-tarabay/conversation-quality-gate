# Conversation Quality Gate

A tested Python service for **human-in-the-loop conversational reply drafting** and **reproducible golden-set evaluation**. It demonstrates the engineering spine around an AI reply system: intent classification, booking and nurture routing, review states, persistence, quality gates, API authentication, logging, tests, Docker, and CI.

> The current generator is a deterministic baseline. No live LLM, real-user deployment, or production conversion result is claimed.

## Business problem

Warm inbound conversations need fast replies without allowing unsafe, off-brand, or incorrectly routed drafts to reach contacts. This service creates reviewable drafts and blocks a release when a fixed evaluation set falls below documented thresholds.

## Architecture

```mermaid
flowchart LR
    A[Inbound message] --> B[Intent classifier]
    B --> C[Route selector]
    C --> D[Draft generator]
    D --> E[Risk checks]
    E --> F[(SQLite draft store)]
    F --> G[Human review]
    H[Golden set] --> I[Evaluation runner]
    I --> J{Quality thresholds}
    J -->|Pass| K[Release candidate]
    J -->|Fail| L[Block release]
```

## Verified features

- Opt-out, booking, positive-reply, question, and fallback classification
- Suppression, booking, nurture, and human-review routing
- Review lifecycle: `needs_review`, `approved`, `rejected`, `edited`
- SQLite persistence with parameterized queries
- Ten-case synthetic golden set and documented pass thresholds
- Intent accuracy, route accuracy, required-phrase recall, and forbidden-phrase violation metrics
- JSON HTTP API using the Python standard library
- Optional constant-time bearer-token validation
- Input limits, safe public errors, and structured logging
- Eight unit and service-level integration tests
- Docker and GitHub Actions CI

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export PYTHONPATH=src
python -m unittest discover -s tests -v
python scripts/evaluate.py
python -m conversation_quality_gate.api
```

The API starts at `http://localhost:8080`.

## Create a draft

```bash
curl -X POST http://localhost:8080/v1/drafts \
  -H 'Content-Type: application/json' \
  -d '{"conversation_id":"demo-1","message":"Can we schedule a meeting?","contact_name":"Alex"}'
```

## Evaluation thresholds

- Intent accuracy >= 0.90
- Route accuracy >= 0.90
- Required-phrase recall >= 0.90
- Forbidden-phrase violation rate = 0.00

Local verification completed before publication: all eight tests passed, the API health and draft endpoints started successfully, and the deterministic baseline passed all ten committed synthetic cases. These results describe only the committed synthetic set.

## Security and privacy

- Credentials are supplied through environment variables.
- Bearer-token comparison uses `hmac.compare_digest`.
- SQLite access uses parameterized queries.
- Request bodies are limited to 1 MB and messages to 10,000 characters.
- Public errors do not expose stack traces.
- Production use requires retention limits, deletion workflows, encryption, access controls, reviewer identity, and privacy review.

## Limitations

- The generator is deterministic rather than an LLM.
- The golden set is small and synthetic.
- There is no CRM, email, calendar, WhatsApp, multi-tenant authorization, or hosted demo.
- Evaluation does not measure real-user satisfaction, booking conversion, or production reliability.
