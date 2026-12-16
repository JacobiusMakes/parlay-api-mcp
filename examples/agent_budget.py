"""Plan one repeated odds request for a private MCP workflow. No network I/O."""

import argparse
import json

SPORTS = {"nba": "basketball_nba", "nfl": "americanfootball_nfl", "nhl": "icehockey_nhl"}
MARKETS = ("h2h", "spreads", "totals")
CALCULATOR = "https://jacobiusmakes.github.io/parlayapi-collections/odds-api-cost/"


def plan(league, markets, minutes, hours, days, readers, budget):
    """Compare separate identical calls with one response per synchronized refresh."""
    if league not in SPORTS:
        raise ValueError("Choose nba, nfl or nhl")
    if not isinstance(markets, (list, tuple)) or not markets:
        raise ValueError("Select at least one market")
    ordered = [name for name in MARKETS if name in markets]
    if len(ordered) != len(markets):
        raise ValueError("Choose h2h, spreads or totals, each at most once")
    if any(type(v) is not int for v in (minutes, hours, days, readers, budget)):
        raise ValueError("Use whole numbers for the schedule and budget")
    if minutes not in (1, 5, 15, 60) or not 1 <= hours <= 24 or not 1 <= days <= 31:
        raise ValueError("Choose 1, 5, 15 or 60 minutes, 1-24 hours and 1-31 days")
    if readers < 1 or budget < 0:
        raise ValueError("Use at least one reader and a nonnegative credit budget")

    refreshes = days * hours * (60 // minutes)
    credits = refreshes * len(ordered)

    def usage(copies):
        return {
            "calls": refreshes * copies,
            "credits": credits * copies,
            "remaining": budget - credits * copies,
        }

    return {
        "example": {
            "name": "parlayapi_get_odds",
            "arguments": {
                "sport_key": SPORTS[league], "regions": "us",
                "markets": ",".join(ordered), "odds_format": "decimal",
            },
        },
        "separate": usage(readers),
        "shared": usage(1),
        "duplicate_credits": (readers - 1) * credits,
        "shared_schedule": (
            f"{CALCULATOR}#schedule-v1/{league}/{minutes}/{hours}/{days}/1/"
            + "-".join(ordered)
        ),
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--league", choices=SPORTS, default="nba")
    p.add_argument("--markets", nargs="+", choices=MARKETS, default=["h2h"])
    p.add_argument("--minutes", type=int, default=1, help="Refresh interval in minutes")
    p.add_argument("--hours", type=int, default=6, help="Whole hours per active day")
    p.add_argument("--days", type=int, default=30, help="Active days in this billing month")
    p.add_argument("--readers", type=int, default=3, help="Readers asking at the same instant")
    p.add_argument("--budget", type=int, default=20000, help="Your credit budget for this job")
    args = p.parse_args(argv)
    try:
        result = plan(**vars(args))
    except ValueError as exc:
        p.error(str(exc))
    print("Example MCP tool arguments (no request sent)")
    print(json.dumps(result["example"]))
    for key in ("separate", "shared"):
        row = result[key]
        balance = row["remaining"]
        label = "left" if balance >= 0 else "over budget"
        print(f"{key.title()}: {row['calls']:,} calls, {row['credits']:,} credits, "
              f"{abs(balance):,} {label}")
    print(f"Duplicate credits avoided if shared: {result['duplicate_credits']:,}")
    print("Edit the single shared schedule:", result["shared_schedule"])


if __name__ == "__main__":
    main()
