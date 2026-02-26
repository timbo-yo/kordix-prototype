"""Testing-Agent implementation for YOLO verification protocol."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import subprocess
import sys


@dataclass(frozen=True)
class VerificationResult:
    passed: bool
    command: list[str]
    exit_code: int
    stdout: str
    stderr: str
    reflection_log: str | None


class TestingAgent:
    """Runs test verification and emits reflection logs on failure."""

    def verify(self, command: list[str] | None = None) -> VerificationResult:
        cmd = command or [
            sys.executable,
            "-m",
            "unittest",
            "discover",
            "-s",
            "tests",
            "-p",
            "test_*.py",
        ]

        process = subprocess.run(cmd, capture_output=True, text=True)
        passed = process.returncode == 0

        reflection_log = None
        if not passed:
            reflection_log = self._build_reflection_log(
                command=cmd,
                stdout=process.stdout,
                stderr=process.stderr,
                exit_code=process.returncode,
            )

        return VerificationResult(
            passed=passed,
            command=cmd,
            exit_code=process.returncode,
            stdout=process.stdout,
            stderr=process.stderr,
            reflection_log=reflection_log,
        )

    @staticmethod
    def _build_reflection_log(command: list[str], stdout: str, stderr: str, exit_code: int) -> str:
        combined = f"{stdout}\n{stderr}".strip()
        if "AssertionError" in combined:
            probable_cause = "Assertion mismatch between expected and actual behavior."
        elif "ImportError" in combined or "ModuleNotFoundError" in combined:
            probable_cause = "Missing or invalid import path/dependency."
        elif "SyntaxError" in combined:
            probable_cause = "Syntax issue in recent code edits."
        else:
            probable_cause = "General test/runtime failure requiring stack trace review."

        timestamp = datetime.now(timezone.utc).isoformat()
        excerpt = "\n".join(combined.splitlines()[-12:])
        return (
            "Reflection Log\n"
            f"timestamp_utc: {timestamp}\n"
            f"command: {' '.join(command)}\n"
            f"exit_code: {exit_code}\n"
            f"probable_cause: {probable_cause}\n"
            "failed_excerpt:\n"
            f"{excerpt}\n"
            "retry_plan: Patch failing path, rerun verification, commit only on green tests."
        )
