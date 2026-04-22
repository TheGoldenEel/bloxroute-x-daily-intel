from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def render_markdown_report(
    report_date: str,
    summary: str,
    insights: str,
    recommendations: list[dict[str, Any]],
) -> str:
    lines: list[str] = [
        f"# bloXroute Daily X Intel - {report_date}",
        "",
        "## What happened",
        summary,
        "",
        "## Insights",
        insights,
        "",
        "## Recommended bloXroute tweets",
    ]

    for idx, rec in enumerate(recommendations, start=1):
        lines.extend(
            [
                f"{idx}. {rec.get('draft_text', '')}",
                f"   - Rationale: {rec.get('rationale', '')}",
                f"   - Score: {rec.get('score', 0)}",
            ]
        )

    lines.extend(
        [
            "",
            f"_Generated at {datetime.now(timezone.utc).isoformat()}_",
        ]
    )
    return "\n".join(lines)


def write_report_file(markdown: str, report_date: str) -> Path:
    output_dir = Path("outputs")
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"daily_report_{report_date}.md"
    path.write_text(markdown, encoding="utf-8")
    return path
