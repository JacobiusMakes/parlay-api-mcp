"""Describe a single flat /props page. No network access or automatic pagination."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any


def page_info(headers: Mapping[str, str], rows: int, *, limit: int = 5000,
              offset: int = 0) -> dict[str, Any]:
    """Copy only known counters and flags. Missing headers do not mean zero."""
    h = {key.lower(): value.strip() for key, value in headers.items()}

    def count(key: str) -> int | None:
        raw = h.get(key, "")
        return int(raw) if len(raw) <= 18 and raw.isascii() and raw.isdecimal() else None

    more = {"true": True, "false": False}.get(h.get("x-result-has-more", "").lower())
    warnings = [label for key, label in (
        ("x-result-degraded", "degraded"),
        ("x-parlay-stale", "stale"),
        ("x-ignored-parameters", "ignored_filters"),
    ) if h.get(key)]
    if h.get("x-result-truncated", "").lower() == "true":
        warnings.append("truncated")
    if more is None:
        warnings.append("pagination_unknown")
    next_offset = None
    if more:
        warnings.append("more_pages")
        cursor = count("x-next-offset")
        if (count("x-result-offset") == offset and count("x-result-limit") == limit
                and cursor == offset + limit and cursor <= 10000 and rows == limit):
            next_offset = cursor
        else:
            warnings.append("narrow_filters")
    return {
        "rows": rows, "has_more": more, "next_offset": next_offset,
        "credits_used": count("x-requests-last"),
        "credits_remaining": count("x-requests-remaining"), "warnings": warnings,
    }
