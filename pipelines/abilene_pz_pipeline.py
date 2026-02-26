"""Pipeline transforms for Abilene P&Z records."""

from __future__ import annotations

from agents.scraper_agent import ZoningCase


def to_development_pipeline_rows(cases: list[ZoningCase]) -> list[dict[str, object]]:
    """Transform scraper records into DB-ready rows for development_pipeline."""

    rows: list[dict[str, object]] = []
    for case in cases:
        rows.append(
            {
                "case_number": case.case_number,
                "status": "Discovered",
                "last_meeting_date": case.planning_meeting_date,
                "sentiment_score": None,
                "shelf_id": None,
            }
        )
    return rows
