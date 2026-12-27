"""Display rules for the static mirror, kept equal to the React app's.

The interactive app formats in the browser (``frontend/src/lib/format.ts`` and
``finance.ts``); the mirror formats at build time. These functions are the
Python side of the same rules, so one company reads the same in both places.
"""

from __future__ import annotations

import datetime
import math
import re
from typing import Any

# Mirrors HIGHLIGHT_KPIS in frontend/src/lib/finance.ts (a test compares them).
HIGHLIGHT_KPIS: list[tuple[str, str, list[str]]] = [
    (
        "revenue",
        "Revenue",
        [
            "RevenueFromContractWithCustomerExcludingAssessedTax",
            "Revenues",
            "SalesRevenueNet",
            "RevenueFromContractWithCustomerIncludingAssessedTax",
        ],
    ),
    ("gross_profit", "Gross profit", ["GrossProfit"]),
    ("op_income", "Operating income", ["OperatingIncomeLoss"]),
    ("net_income", "Net income", ["NetIncomeLoss"]),
    ("eps", "EPS (basic)", ["EarningsPerShareBasic"]),
    ("ocf", "Operating cash flow", ["NetCashProvidedByUsedInOperatingActivities"]),
    ("cash", "Cash & equivalents", ["CashAndCashEquivalentsAtCarryingValue"]),
    ("assets", "Total assets", ["Assets"]),
    ("liabilities", "Total liabilities", ["Liabilities"]),
    ("equity", "Stockholders' equity", ["StockholdersEquity"]),
]
REVENUE_CONCEPTS = HIGHLIGHT_KPIS[0][2]


def _num(value: Any) -> float | None:
    try:
        n = float(value)
    except (TypeError, ValueError):
        return None
    return n if math.isfinite(n) else None


def _is_per_share(unit: str) -> bool:
    return "/share" in unit


def _grouped(n: float, digits: int) -> str:
    text = f"{n:,.{digits}f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def compact(value: Any, *, currency: bool = False) -> str:
    """1.23T / 45.60B / 12.3K, the app's ``compact()``."""
    n = _num(value)
    if n is None:
        return "—"
    size = abs(n)
    for limit, digits, suffix in ((1e12, 2, "T"), (1e9, 2, "B"), (1e6, 2, "M"), (1e3, 1, "K")):
        if size >= limit:
            text = f"{size / limit:.{digits}f}{suffix}"
            break
    else:
        text = _grouped(size, 2)
    return f"{'-' if n < 0 else ''}{'$' if currency else ''}{text}"


def by_unit(value: Any, unit: str | None) -> str:
    """Compact value formatted by its XBRL unit, the app's ``byUnit()``."""
    n = _num(value)
    if n is None:
        return "—"
    u = (unit or "").lower()
    if u == "ratio":
        return f"{n:.2f}"
    if u in ("pct", "percent"):
        return f"{n:.1%}"
    if _is_per_share(u):
        return f"{'-' if n < 0 else ''}${abs(n):.2f}"
    return compact(n, currency="usd" in u)


def full_precision(value: Any, unit: str | None) -> str:
    """Uncompacted value for hover text, the app's ``fullPrecision()``."""
    n = _num(value)
    if n is None:
        return ""
    u = (unit or "").lower()
    sign = "-" if n < 0 else ""
    if _is_per_share(u):
        return f"{sign}${abs(n):,.2f}"
    if "usd" in u:
        return f"{sign}${abs(n):,.0f}"
    return _grouped(n, 4)


def unit_label(unit: str | None) -> str:
    u = (unit or "").lower()
    if _is_per_share(u):
        return "USD/share"
    if "usd" in u:
        return "USD"
    return "" if u in ("pure", "number", "ratio", "pct", "percent") else (unit or "")


def metric_value(key: str, value: Any, unit: str | None) -> str:
    """Derived-metric display, the app's ``formatDerivedMetric()``."""
    n = _num(value)
    if n is None:
        return "—"
    if "margin" in key or "intensity" in key:
        return f"{n:.1%}"
    if (unit or "").lower() == "ratio":
        return f"{n:.2f}x"
    return by_unit(n, unit)


def humanize(key: str) -> str:
    """gross_margin -> Gross Margin."""
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", key.replace("_", " "))
    return re.sub(r"\b\w", lambda m: m.group().upper(), text)


def _date(value: Any) -> datetime.date | None:
    if isinstance(value, datetime.date):
        return value
    try:
        return datetime.date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def display_date(value: Any) -> str:
    """2026-09-26 -> Sep 26, 2026."""
    d = _date(value)
    return f"{d:%b} {d.day}, {d.year}" if d else (str(value) if value else "—")


def period_span(row: dict[str, Any]) -> str:
    """Length of a durational fact ("3 mo"); empty for point-in-time facts."""
    start, end = _date(row.get("period_start")), _date(row.get("period_end"))
    if not start or not end:
        return ""
    months = round((end - start).days / 30.4)
    return f"{months} mo" if months > 0 else ""


def pick_highlights(latest: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """The headline KPIs that have data, from ``latest_by_concepts`` output.

    Each takes its chain's most recently reported fact (a tie goes to the earlier
    concept): companies switch XBRL tags, so the first tag can be years stale.
    """
    out = []
    for key, label, concepts in HIGHLIGHT_KPIS:
        rows = [latest[c] for c in concepts if c in latest and latest[c]["value"] is not None]
        if not rows:
            continue
        row = max(rows, key=lambda r: r["period_end"] or "")
        out.append(
            {
                "key": key,
                "label": label,
                "concept": row["concept"],
                "value": row["value"],
                "value_display": by_unit(row["value"], row["unit"]),
                "value_full": full_precision(row["value"], row["unit"]),
                "period_start": row["period_start"],
                "period_end": row["period_end"],
                "span": period_span(row),
                "unit": row["unit"],
                "unit_label": unit_label(row["unit"]),
            }
        )
    return out


def highlight_ratios(headline: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Margins and liabilities/equity, each only when both inputs cover the same period."""
    by_key = {h["key"]: h for h in headline}
    out = []
    for label, top, bottom, percent in (
        ("Gross margin", "gross_profit", "revenue", True),
        ("Operating margin", "op_income", "revenue", True),
        ("Net margin", "net_income", "revenue", True),
        ("Liabilities / equity", "liabilities", "equity", False),
    ):
        a, b = by_key.get(top), by_key.get(bottom)
        if not a or not b or not b["value"]:
            continue
        if (a["period_start"], a["period_end"]) != (b["period_start"], b["period_end"]):
            continue
        value = a["value"] / b["value"]
        tone = ("pos" if value > 0 else "neg" if value < 0 else "") if percent else ""
        out.append(
            {
                "label": label,
                "display": f"{value:.1%}" if percent else f"{value:.2f}x",
                "tone": tone,
            }
        )
    return out


def trend_chart(series: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Geometry for the server-rendered revenue chart (a 100x100 stretched viewBox).

    ``series`` is newest first, as ``timeseries_for_concepts`` returns it.
    """
    rows = [p for p in reversed(series) if p["value"] is not None and p["period_end"]]
    if len(rows) < 2:
        return None
    values = [float(p["value"]) for p in rows]
    low, high = min(0.0, *values), max(0.0, *values)
    span = (high - low) or 1.0
    days = [datetime.date.fromisoformat(p["period_end"]).toordinal() for p in rows]
    width = (days[-1] - days[0]) or 1
    points = [
        (100 * (d - days[0]) / width, 100 * (high - v) / span)
        for d, v in zip(days, values, strict=True)
    ]
    line = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    base = 100 * high / span
    return {
        "line": line,
        "area": f"0,{base:.2f} {line} 100,{base:.2f}",
        "ticks": [compact(high - span * i / 4, currency=True) for i in range(5)],
        "start": rows[0]["period_end"][:7],
        "end": rows[-1]["period_end"][:7],
        "first": compact(values[0], currency=True),
        "last": compact(values[-1], currency=True),
    }
