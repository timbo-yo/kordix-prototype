"""Scraper-Agent for the Abilene Planning & Zoning portal."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import html
import json
import logging
import re
from typing import Iterable
from urllib.request import Request, urlopen


LOGGER = logging.getLogger(__name__)

ABILENE_PZ_URL = "https://abilenetx.portal.civicclerk.com/"
CASE_NUMBER_PATTERN = re.compile(r"^[A-Z]{1,8}-\d{4}-\d{2}$")
DATE_PATTERN = re.compile(r"([A-Za-z]+\s+\d{1,2},\s+\d{4})")


@dataclass(frozen=True)
class ZoningCase:
    """Single planning/zoning case extracted from the city portal."""

    case_number: str
    sign_location: str
    request_summary: str
    planning_meeting_date: str | None
    city_council_hearing_date: str | None
    source_url: str
    scraped_at_utc: str

    def to_dict(self) -> dict[str, str | None]:
        return asdict(self)


class AbilenePZScraperAgent:
    """Scrapes and parses Planning & Zoning case records from Abilene portal."""

    def __init__(self, source_url: str = ABILENE_PZ_URL, timeout_seconds: int = 30) -> None:
        self.source_url = source_url
        self.timeout_seconds = timeout_seconds

    def scrape(self) -> list[ZoningCase]:
        page_html = self.fetch_source_html()
        return self.parse_cases(page_html)

    def fetch_source_html(self) -> str:
        LOGGER.info("Fetching source page: %s", self.source_url)
        request = Request(
            self.source_url,
            headers={"User-Agent": "Kordix-Scraper/0.1 (+https://kordix.local)"},
        )
        with urlopen(request, timeout=self.timeout_seconds) as response:
            return response.read().decode("utf-8", errors="replace")

    def parse_cases(self, page_html: str) -> list[ZoningCase]:
        text = self._html_to_text(page_html)
        return self.parse_cases_from_text(text)

    def parse_cases_from_text(self, text: str) -> list[ZoningCase]:
        """Public parser entry used by tests and scraper runtime."""

        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if not lines:
            return []

        cases: list[ZoningCase] = []
        i = 0
        while i < len(lines):
            line = lines[i]
            if not line.startswith("Planning & Zoning:"):
                i += 1
                continue

            planning_date = self._normalize_date(line.split(":", 1)[1].strip())
            i += 1

            city_council_date = None
            if i < len(lines) and lines[i].startswith("City Council Final Reading"):
                city_council_date = self._normalize_date(lines[i].split(":", 1)[1].strip())
                i += 1

            if i < len(lines) and "Sign Location" in lines[i] and "Case Number" in lines[i]:
                i += 1

            block_lines: list[str] = []
            while i < len(lines) and not lines[i].startswith("Planning & Zoning:"):
                if lines[i].startswith("See the LAND USE MATRIX"):
                    break
                block_lines.append(lines[i])
                i += 1

            cases.extend(
                self._parse_block_lines(
                    block_lines=block_lines,
                    planning_date=planning_date,
                    city_council_date=city_council_date,
                )
            )

        return cases

    def dump_cases_json(self, cases: Iterable[ZoningCase], output_path: str) -> None:
        payload = [case.to_dict() for case in cases]
        with open(output_path, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)

    def _parse_block_lines(
        self,
        block_lines: list[str],
        planning_date: str | None,
        city_council_date: str | None,
    ) -> list[ZoningCase]:
        case_indices = [idx for idx, value in enumerate(block_lines) if CASE_NUMBER_PATTERN.match(value)]
        if not case_indices:
            return []

        captured_at = datetime.now(timezone.utc).isoformat()
        parsed_cases: list[ZoningCase] = []

        for position, case_idx in enumerate(case_indices):
            next_case_idx = case_indices[position + 1] if position + 1 < len(case_indices) else len(block_lines)
            case_number = block_lines[case_idx]
            sign_location = block_lines[case_idx - 1] if case_idx > 0 else ""

            request_start = case_idx + 1
            request_end = next_case_idx - 1 if position + 1 < len(case_indices) else next_case_idx
            request_summary = " ".join(block_lines[request_start:request_end]).strip()

            parsed_cases.append(
                ZoningCase(
                    case_number=case_number,
                    sign_location=sign_location,
                    request_summary=request_summary,
                    planning_meeting_date=planning_date,
                    city_council_hearing_date=city_council_date,
                    source_url=self.source_url,
                    scraped_at_utc=captured_at,
                )
            )

        return parsed_cases

    @staticmethod
    def _normalize_date(value: str) -> str | None:
        cleaned = value.replace("\xa0", " ").strip()
        date_match = DATE_PATTERN.search(cleaned)
        if not date_match:
            return None

        parsed = datetime.strptime(date_match.group(1), "%B %d, %Y")
        return parsed.date().isoformat()

    @staticmethod
    def _html_to_text(page_html: str) -> str:
        without_scripts = re.sub(r"<script[^>]*>.*?</script>", " ", page_html, flags=re.I | re.S)
        without_styles = re.sub(r"<style[^>]*>.*?</style>", " ", without_scripts, flags=re.I | re.S)
        with_breaks = re.sub(r"</(p|div|section|h1|h2|h3|h4|h5|li|tr|br)>", "\n", without_styles, flags=re.I)
        stripped = re.sub(r"<[^>]+>", " ", with_breaks)
        unescaped = html.unescape(stripped)
        normalized = re.sub(r"[ \t]+", " ", unescaped)
        normalized = normalized.replace("\xa0", " ")
        normalized = re.sub(r"\n{2,}", "\n", normalized)
        return normalized
