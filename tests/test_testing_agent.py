from __future__ import annotations

import sys
import unittest

from agents.testing_agent import TestingAgent


class TestingAgentTests(unittest.TestCase):
    def test_reflection_log_is_emitted_on_failure(self) -> None:
        agent = TestingAgent()
        # Controlled failing command for protocol validation.
        result = agent.verify([sys.executable, "-c", "import sys; sys.exit(3)"])

        self.assertFalse(result.passed)
        self.assertEqual(result.exit_code, 3)
        self.assertIsNotNone(result.reflection_log)
        self.assertIn("Reflection Log", result.reflection_log or "")


if __name__ == "__main__":
    unittest.main()
