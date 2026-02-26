"""Run the Scraper-Agent against the Abilene P&Z portal."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from agents.scraper_agent import AbilenePZScraperAgent
from core.logging_utils import configure_logging


DEFAULT_OUTPUT = "data/raw/abilene_pz_cases.json"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Abilene P&Z scraper")
    parser.add_argument("--output", default=DEFAULT_OUTPUT, help="Output JSON path")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    configure_logging()

    agent = AbilenePZScraperAgent()
    cases = agent.scrape()

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    agent.dump_cases_json(cases, args.output)

    print(f"Scraped {len(cases)} zoning cases to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
