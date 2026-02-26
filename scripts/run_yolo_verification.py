"""YOLO verification entrypoint: test before commit."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from agents.testing_agent import TestingAgent


def main() -> int:
    tester = TestingAgent()
    result = tester.verify()

    if result.passed:
        print("Testing-Agent: verification passed. Safe to commit.")
        return 0

    print("Testing-Agent: verification failed.")
    print(result.reflection_log or "Reflection Log unavailable")
    return result.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
