from __future__ import annotations

from pathlib import Path
import unittest

from agents.scraper_agent import AbilenePZScraperAgent


FIXTURE = Path(__file__).parent / "fixtures" / "abilene_pz_sample.txt"


class ScraperAgentTests(unittest.TestCase):
    def test_parse_cases_from_text_extracts_expected_records(self) -> None:
        content = FIXTURE.read_text(encoding="utf-8")
        agent = AbilenePZScraperAgent()
        rows = agent.parse_cases_from_text(content)

        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0].case_number, "Z-2025-03")
        self.assertEqual(rows[0].sign_location, "2002 Merchant St.")
        self.assertEqual(rows[0].planning_meeting_date, "2026-03-03")
        self.assertEqual(rows[0].city_council_hearing_date, "2026-03-26")
        self.assertIn("vehicle sales", rows[0].request_summary)

        self.assertEqual(rows[2].case_number, "Z-2025-05")
        self.assertEqual(rows[2].planning_meeting_date, "2026-04-07")
        self.assertEqual(rows[2].city_council_hearing_date, "2026-04-23")


if __name__ == "__main__":
    unittest.main()
