"""Compare decimal prices for a single game's full-game moneyline, spread or total."""
from math import isfinite


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        return None
    try:
        number = float(value)
    except (ValueError, OverflowError):
        return None
    return number if isfinite(number) else None


def _label(value):
    return value.strip().casefold() if isinstance(value, str) else ""


def _rows(value):
    if isinstance(value, list):
        for item in value:
            if isinstance(item, dict):
                yield item


def best_moneyline(event: dict) -> list[dict]:
    """Rank named decimal moneylines and keep the winner's own two clocks."""
    home, away = event.get("home_team"), event.get("away_team")
    names = {_label(name): name for name in (home, away, "Draw")}
    if "" in names or len(names) != 3:
        return []

    winners = {}
    for book in _rows(event.get("bookmakers")):
        if not _label(book.get("key")):
            continue
        for market in _rows(book.get("markets")):
            if market.get("key") != "h2h":
                continue
            for row in _rows(market.get("outcomes")):
                side = _label(row.get("name"))
                price = _number(row.get("price"))
                if side not in names or price is None or price <= 1:
                    continue
                if row.get("point") is not None:
                    continue
                if side in winners and price <= winners[side]["price"]:
                    continue
                # Keep last_update at book scope for existing consumers.
                winner = dict(name=names[side], price=price, point=None,
                              bookmaker=book["key"], last_update=book.get("last_update"))
                clock = market.get("last_update")
                if isinstance(clock, str) and clock.strip():
                    winner["market_last_update"] = clock
                winners[side] = winner
    return list(winners.values())


def best_at_point(event: dict, market: str) -> tuple[list[dict], list[dict]]:
    """Return the best quote per side at the main point, then at alternatives."""
    if market == "spreads":
        sides = (_label(event.get("home_team")), _label(event.get("away_team")))
        if not all(sides) or sides[0] == sides[1]:
            return [], []
    elif market == "totals":
        sides = ("over", "under")
    else:
        raise ValueError("Expected spreads or totals")

    by_line = {}
    sources = {}
    points = []
    for book in event.get("bookmakers") or []:
        if not isinstance(book, dict):
            continue
        key = book.get("key")
        if not _label(key):
            continue
        for group in book.get("markets") or []:
            if not isinstance(group, dict):
                continue
            if group.get("key") != market:
                continue
            for quote in group.get("outcomes") or []:
                if not isinstance(quote, dict):
                    continue
                side = _label(quote.get("name"))
                price = _number(quote.get("price"))
                point = _number(quote.get("point"))
                if side not in sides or point is None or price is None or price <= 1:
                    continue
                # Group spreads from the home team's perspective. Keep each
                # quoted sign in the answer, including an away team's +3.5.
                line = -point if market == "spreads" and side == sides[1] else point
                points.append(line)
                sources.setdefault(line, set()).add(_label(key))
                winners = by_line.setdefault(line, {})
                if side not in winners or price > winners[side]["price"]:
                    winners[side] = dict(name=quote["name"], point=point, price=price,
                                         bookmaker=key, last_update=book.get("last_update"))

    if not points:
        return [], []
    # Prefer both sides, then the most distinct books. Break ties by distance
    # to the upper median of quoted points, then by the lower line.
    middle = sorted(points)[len(points) // 2]
    main = min(by_line, key=lambda p: (-len(by_line[p]), -len(sources[p]),
                                       abs(p - middle), p))
    alternatives = []
    for side in sides:
        for line in sorted(by_line):
            if line != main and side in by_line[line]:
                quote = by_line[line][side]
                alternatives.append({k: quote[k] for k in ("name", "point", "price", "bookmaker")})
    return list(by_line[main].values()), alternatives
