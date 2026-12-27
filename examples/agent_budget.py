"""Budget scheduled game odds and optional player props pages offline. No network I/O."""

import argparse
import json

SPORTS = {"nba": "basketball_nba", "nfl": "americanfootball_nfl", "nhl": "icehockey_nhl"}
MARKETS = ("h2h", "spreads", "totals")
PROPS_PAGE_CREDITS = 3
CALCULATOR = "https://jacobiusmakes.github.io/parlayapi-collections/odds-api-cost/"


def plan(league, markets, minutes, hours, days, readers, budget, *,
         shared_checks=None, props_pages=0):
    """Budget one private workflow, with the same sharing pattern each active day."""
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

    if type(props_pages) is not int or props_pages < 0:
        raise ValueError("Use a nonnegative whole number for total props pages")

    daily = hours * (60 // minutes)
    if shared_checks is not None and (type(shared_checks) is not int or not 0 <= shared_checks <= daily):
        raise ValueError(f"Use 0 to {daily} shared checks per active day")

    def usage(shared):
        calls = days * (shared + (daily - shared) * readers)
        # Props are already a period total across readers, independent of odds sharing.
        credits = calls * len(ordered) + props_pages * PROPS_PAGE_CREDITS
        calls += props_pages
        return {"calls": calls, "credits": credits, "remaining": budget - credits}

    separate, shared = usage(0), usage(daily)
    if separate["remaining"] >= 0:
        minimum = 0
    elif shared["remaining"] < 0:
        minimum = None
    else:
        # Each additional daily shared check removes readers - 1 calls on every active day.
        savings = days * (readers - 1) * len(ordered)
        minimum = (-separate["remaining"] + savings - 1) // savings

    return {
        "example": {
            "name": "parlayapi_get_odds",
            "arguments": {
                "sport_key": SPORTS[league], "regions": "us",
                "markets": ",".join(ordered), "odds_format": "decimal",
            },
        },
        "separate": separate,
        "shared": shared,
        "mixed": usage(shared_checks) if shared_checks is not None else None,
        "checks_per_day": daily,
        "minimum_shared_checks": minimum,
        "duplicate_credits": separate["credits"] - shared["credits"],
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
    p.add_argument("--shared-checks", type=int,
                   help="Checks per active day where all readers reuse one response. "
                        "At every other check each reader calls separately.")
    p.add_argument("--props-pages", type=int, default=0,
                   help="Total billable props pages across all readers for the entire "
                        "period, including first pages. Each page costs 3 credits.")
    args = p.parse_args(argv)
    try:
        result = plan(**vars(args))
    except ValueError as exc:
        p.error(str(exc))
    print("Example MCP tool arguments (no request sent)")
    print(json.dumps(result["example"]))
    if args.props_pages:
        print(f"All totals include {args.props_pages:,} props pages "
              f"({args.props_pages * PROPS_PAGE_CREDITS:,} credits). Only game odds sharing varies.")
    for key in ("separate", "shared", "mixed"):
        row = result[key]
        if row is None:
            continue
        balance = row["remaining"]
        label = "left" if balance >= 0 else "over budget"
        print(f"{key.title()}: {row['calls']:,} calls, {row['credits']:,} credits, "
              f"{abs(balance):,} {label}")
        if args.props_pages and balance >= 0:
            print(f"  Room for {balance // PROPS_PAGE_CREDITS:,} more props pages at this budget.")
    if result["mixed"] is None:
        print(f"Duplicate credits avoided if shared: {result['duplicate_credits']:,}")
    else:
        saved = result["separate"]["credits"] - result["mixed"]["credits"]
        print(f"Credits saved by this mix versus separate calls: {saved:,}")
    minimum = result["minimum_shared_checks"]
    if minimum is None:
        print("Even full sharing exceeds this budget.")
    elif minimum == 0:
        print("Separate calls fit this budget.")
    else:
        print(f"To fit the budget, share at least {minimum} of {result['checks_per_day']} "
              "checks each active day.")
    section = ("how-many-player-props-pages-fit" if args.props_pages
               else "when-only-some-checks-are-shared")
    print("Worked example: https://github.com/JacobiusMakes/parlay-api-mcp/blob/main/"
          f"docs/agent-budget.md#{section}")
    print("Calculator for the fully shared game odds schedule (excludes props):",
          result["shared_schedule"])


if __name__ == "__main__":
    main()
