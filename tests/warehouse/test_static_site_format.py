"""The mirror's display rules must equal the React app's (format.ts, finance.ts)."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest

from warehouse.services import static_site_format as fmt

ROOT = Path(__file__).resolve().parents[2]
needs_frontend = pytest.mark.skipif(
    not (ROOT / "frontend/src").exists(), reason="the Docker test image has no frontend/"
)


@pytest.mark.parametrize(
    ("value", "unit", "expected"),
    [
        (478_834_000_000, "USD", "$478.83B"),
        (-1_234, "USD", "-$1.2K"),
        (9.01, "USD/shares", "$9.01"),
        (0.441, "pct", "44.1%"),
        (1.5, "ratio", "1.50"),
        (15_000_000, "shares", "15.00M"),
        (10, None, "10"),
        (None, "USD", "—"),
    ],
)
def test_by_unit(value, unit, expected):
    assert fmt.by_unit(value, unit) == expected


def test_metric_value_and_labels():
    assert fmt.metric_value("gross_margin", 0.462, "ratio") == "46.2%"
    assert fmt.metric_value("current_ratio", 8.5, "ratio") == "8.50x"
    assert fmt.humanize("gross_margin") == "Gross Margin"
    assert fmt.display_date("2026-09-06") == "Sep 6, 2026"
    assert fmt.display_date("") == "—"
    assert fmt.full_precision(383285000000, "USD") == "$383,285,000,000"


def test_trend_chart_needs_two_points_and_keeps_zero_in_range():
    older = {"period_end": "2022-12-31", "value": -50.0}
    newer = {"period_end": "2023-12-31", "value": 50.0}
    assert fmt.trend_chart([newer]) is None
    trend = fmt.trend_chart([newer, older])
    assert trend["line"] == "0.00,100.00 100.00,0.00"
    assert trend["area"].startswith("0,50.00 ")


@needs_frontend
def test_highlight_kpis_match_the_app():
    source = (ROOT / "frontend/src/lib/finance.ts").read_text(encoding="utf-8")
    block = source.split("HIGHLIGHT_KPIS: ConceptSpec[] = [")[1].split("\n];")[0]
    keys = re.findall(r"key: '(\w+)'", block)
    concepts = [
        re.findall(r"'(\w+)'", chain) for chain in re.findall(r"concepts: \[(.*?)\]", block, re.S)
    ]
    assert [(k, c) for k, _label, c in fmt.HIGHLIGHT_KPIS] == list(zip(keys, concepts, strict=True))


@needs_frontend
def test_site_assets_match_the_app():
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools/sync_site_assets.py"), "--check"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"{result.stdout}Run tools/sync_site_assets.py --write"
