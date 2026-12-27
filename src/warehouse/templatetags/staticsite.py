"""Template filters for the static mirror (see ``static_site_format``)."""

from __future__ import annotations

from django import template

from warehouse.services import static_site_format as fmt

register = template.Library()

register.filter("display_date", fmt.display_date)
register.filter("humanize_key", fmt.humanize)
register.filter("compact", fmt.compact)


@register.filter
def initials(company: dict) -> str:
    """The two-letter avatar the app shows: ticker first, then name."""
    return str(company.get("ticker") or company.get("name") or "")[:2].upper()


@register.filter
def signed(value: float) -> str:
    """+1.2K / -3.4M, the app's ``signed()``."""
    return f"+{fmt.compact(value)}" if value > 0 else fmt.compact(value)
