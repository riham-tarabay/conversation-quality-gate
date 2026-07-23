#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json

from conversation_quality_gate.engine import ReplyEngine
from conversation_quality_gate.evaluation import evaluate, load_cases


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the deterministic golden-set quality gate.")
    parser.add_argument("--golden-set", default="golden_sets/investor_replies.jsonl")
    parser.add_argument("--output", default="evaluation_results.json")
    args = parser.parse_args()
    result = evaluate(ReplyEngine(), load_cases(args.golden_set))
    with open(args.output, "w", encoding="utf-8") as handle:
        json.dump(result.to_dict(), handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(json.dumps(result.to_dict(), indent=2, sort_keys=True))
    return 0 if result.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
