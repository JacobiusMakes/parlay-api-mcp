# Check one sport on the public board

Does the board currently list the sport your project needs? The public MCP tool returns sport keys and event counts. This check uses the installed server, makes one public data request and works without an account, API key or language model.

To check another league, [find its sport key](https://jacobiusmakes.github.io/parlayapi-notebooks/league-key-finder/), select **Load public board** and search by name. Copy the key and replace `basketball_nba` in the example below. The two requests can return different counts if the board changes.

[Cuotas de LaLiga en español](cuotas-laliga.md) · ¿Por qué la demo devuelve un error 400 si la liga está en el catálogo? Prueba el cálculo 1X2 sin clave y prepara una consulta para tu asistente.

[Which NHL games are on tonight?](nhl-canada.md) · [Quels matchs de la LNH ce soir ?](nhl-canada.md#quels-matchs-de-la-lnh-ce-soir)

A UTC date filter drops four of five games in this sample. Check the new Vancouver time offset and compare the cost of running a dashboard in two cities.

Already have the event count? [Turn one NBA odds response into bookmaker rows](#nba-moneyline-rows) and see the monthly cost of checking every five minutes. If you pass a list of sportsbooks, [price it before connecting your key](#what-does-the-eleventh-book-cost).

Comparing spreads or totals? [See how one point can change the result](#compare-prices-at-the-same-line) with a small offline example.

[40 points on an Over 40 line](nba-player-points.md) · [O que acontece se o jogador fizer exatamente 40 pontos?](pontos-nba.md)

Checking player lines? [Measure a hosted request](#how-much-does-one-hosted-props-question-cost) or [replay a partial NBA props response](#did-my-assistant-see-every-player-prop) and calculate the cost of a second page.

## Run the example

From a checkout of this repository, install the server in a Python virtual environment and run the example.

```sh
python -m pip install 'parlayapi-mcp==0.3.8'
python examples/first_board_check.py basketball_nba
```

The output includes the requested sport key, status, event count, tool name and UTC receipt time. A listed row with a count of zero stays zero. An absent row produces `not_listed` and a null count. A listed row with a missing or invalid count produces `count_unknown`. A tool error exits without recording an observation. [Example source](../examples/first_board_check.py)

## Check the NBA board in Codex CLI

If you already use Codex CLI, open a terminal in your project and start a session with the hosted board. This command uses Bash or Zsh quoting. Your usual Codex model access applies. The sports board needs neither a ParlayAPI account nor a local Python server.

```sh
codex -c 'mcp_servers.parlayapi_board={url="https://parlay-api.com/mcp/http",enabled_tools=["parlayapi_live_sports"]}'
```

Enter `/mcp` in the session. Under `parlayapi_board`, look for `parlayapi_live_sports`. The setting applies to this invocation and exposes one tool from this server. Other Codex tools follow your existing configuration. [Codex MCP configuration reference](https://developers.openai.com/codex/mcp/)

Then ask:

> Call parlayapi_live_sports once. Find the exact basketball_nba row and report its event_count, including zero. Only call the sport absent if you can inspect the whole list. If the call fails, the count is invalid, the row is duplicated or the output is cut short, report that the count is unknown and stop.

On December 4, 2026 at 15:55 UTC, one call through the Codex client returned `basketball_nba` with `event_count: 25`. That was the board count at the time of the check. To inspect one game's bookmaker, market and price, [open the public odds preview](https://parlay-api.com/try). For a keyed NBA request, [create a free account with NBA moneylines selected](https://parlay-api.com/signup?next=%2Fplayground%3Fsport%3Dbasketball_nba%26markets%3Dh2h%23project&utm_source=github&utm_medium=codex_guide&utm_campaign=mcp_setup&utm_content=codex_nba_project). This opens a web project. The one-tool Codex session above still only has access to the public board.

## What does one more NBA game night cost?

Your script checks one US moneyline board per minute for four hours. On night four you reach 960 credits. On night five you need 1,200. Would you have to upgrade if you ran the same check every five minutes for 20 nights?

The board session above cannot look up plans. To check prices without sharing a key, close that session and use this separate Bash or Zsh command. Your normal Codex usage applies.

```sh
codex -c 'mcp_servers.parlayapi_prices={url="https://parlay-api.com/mcp/http",enabled_tools=["parlayapi_get_pricing"]}'
```

In `/mcp`, check that `parlayapi_prices` lists only `parlayapi_get_pricing`. Other configured servers are unaffected. Choose one request below.

**English**

> Call only parlayapi_get_pricing once with no arguments. Compare 20 four-hour NBA sessions in one month at five-minute and one-minute intervals. Count one credit per check of the full US moneyline board. Show total credits, lowest sufficient monthly plan and USD price for each. If pricing is missing, stop.

**[Brasil](https://parlay-api.com/tools/odds-api-pt-br)**

> Use apenas parlayapi_get_pricing, uma vez, sem argumentos. Vou consultar as cotações de vitória na NBA por quatro horas em 20 dias do mês. Cada consulta à rodada inteira na região dos EUA custa um crédito. Compare intervalos de cinco minutos e de um minuto. Mostre o consumo mensal e o plano mais barato com créditos suficientes em cada caso, com preço em dólares. Se faltarem preços, pare.

**[España](https://parlay-api.com/tools/odds-api-es)**

> Llama solo a parlayapi_get_pricing una vez, sin argumentos. Quiero consultar las cuotas de ganador de toda la jornada de la NBA en la región de EE. UU. durante cuatro horas al día, 20 días al mes. Cada consulta cuesta un crédito. Compara intervalos de cinco minutos y de un minuto. Indica el consumo mensual, el plan más barato que lo cubre y su precio en dólares en cada caso. Si faltan precios, para.

On December 31, 2026 the Codex client returned these allowances from the hosted pricing tool. You can check the arithmetic yourself.

- **Every five minutes** — 20 × 4 × 12 = 960 credits. [Free](https://parlay-api.com/signup?utm_source=github&utm_medium=codex_guide&utm_campaign=codex_nba_prices&utm_content=free) includes 1,000.
- **Every minute** — 20 × 4 × 60 = 4,800 credits. [Starter at US$5 a month](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=codex_guide&utm_campaign=codex_nba_prices&utm_content=starter) includes 20,000.

These are private research examples with one market, one region and no other usage. More games on the same board cost no extra calls. Budget separately for retries. Already have an account? [Review your plan](https://parlay-api.com/upgrade).

## Try it in your MCP client

With ParlayAPI connected, paste this request and substitute the sport key you need.

> Check whether the public board lists `basketball_nba`. Call only `parlayapi_live_sports`, once. Match the exact sport key and report the returned event count, with the tool name as its source. If the row or count is missing, say which is missing. If the call fails, report the error and stop. Leave account tools unused.

## Interpret the answer

Suppose a fictional board returns `{"key":"basketball_nba","event_count":3}`. That supports the sentence “The board listed three NBA events when checked.” It gives you no bookmaker, period, market, price or quote timestamp. A request to show *a current NBA price* still needs the event, bookmaker, market, period and outcome before choosing an odds lookup. If the selected outcome has a null price, leave the price unknown.

## Can I compare the same game at two books?

[Check a public NBA sample](https://jacobiusmakes.github.io/parlayapi-collections/two-books/) and choose **Check the NBA sample**. This separate browser request returns up to five games. The count can differ from the MCP board. For a comparison, look for both team prices and a market timestamp at each book.

Try this fictional example in your assistant before using your own data.

> Use only these notes. Do not call any tools. In game 17, the Comets play the Owls. Book A has Comets +120 and Owls -140 at 18:03 UTC. Book B has Comets +125 and no Owls price at 18:02 UTC on the same day. Can I compare the Comets? Can I compare both teams? Which quote is older?

The Comets have a quoted price at each book. Book B's quote is one minute older. A complete two-team comparison is missing the Owls price at Book B. Keep that field empty. The timestamps cannot establish that both prices were available at the same instant.

For a project that already has a specific odds row, the [evaluation lab](https://parlay-api.com/tools/evaluation-lab) lets you check the fields that matter to your application.

## How old is the best moneyline?

At noon, both sportsbooks show a noon update. Book B offers the Owls
at 2.20. Its moneyline timestamp is **11:51**. Book A offers 2.10 with
an **11:59** timestamp. If your project requires market timestamps within
two minutes of noon, which price passes?

Run this fictional game from the repository root with Python 3.10+.
It uses the standard library and makes no requests.

```python
from parlayapi_mcp.lines import best_moneyline

def book(key, minute, home, away):
    return {
        "key": key, "last_update": "2026-01-01T12:00:00Z",
        "markets": [{
            "key": "h2h", "last_update": f"2026-01-01T11:{minute}:00Z",
            "outcomes": [{"name": "Owls", "price": home},
                         {"name": "Comets", "price": away}],
        }],
    }

game = {"home_team": "Owls", "away_team": "Comets",
        "bookmakers": [book("A", 59, 2.10, 1.90), book("B", 51, 2.20, 1.80)]}
for quote in best_moneyline(game):
    print(quote["name"], quote["price"], quote["bookmaker"],
          quote.get("market_last_update", "unknown"))
```

The highest Owls price comes from B, **nine minutes** behind the check.
Only A's Owls quote passes your two-minute rule. The helper ranks prices
without an age filter. To find the best eligible price, filter the original
markets **before** ranking. Once you have just the winner, you can't recover
the runner-up from it. Continue in the same Python session to apply
the cutoff to the original game.

```python
from datetime import datetime, timedelta, timezone

at = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)

def recent(market):
    stamp = market.get("last_update")
    if not isinstance(stamp, str):
        return False
    try:
        if stamp.endswith("Z"):
            stamp = stamp[:-1] + "+00:00"
        seen = datetime.fromisoformat(stamp)
        age = at - seen
    except (TypeError, ValueError, OverflowError):
        return False
    return timedelta(0) <= age <= timedelta(minutes=2)

eligible = [dict(b, markets=[m for m in b["markets"] if recent(m)])
            for b in game["bookmakers"]]
for quote in best_moneyline(dict(game, bookmakers=eligible)):
    print(quote["name"], quote["price"], quote["bookmaker"])
```

This time A wins both comparisons, with 2.10 for the Owls and 1.90
for the Comets. A missing timestamp can't pass the filter.

In this checkout, `parlayapi_best_line` for `h2h` keeps the sportsbook's
`last_update` and adds the winning market's `market_last_update` when supplied.
If the latter is missing or invalid, the market age is unknown. These times
alone can't establish when the price changed or whether it is still available.
The example uses the repository source. Don't assume the hosted tool or an
installed package has the extra field.

### Does a second tool call cost anything?

For one US NBA moneyline board, both `parlayapi_get_odds` and
`parlayapi_best_line` make their own odds request in this checkout.
Every five minutes for four hours on 18 nights gives 864 checks,
stopping before the end of each window. At one credit per request:

- **864 credits** for one call per check. Fetch the board once with
  `parlayapi_get_odds`, then rank each event locally with the helper above.
  [Free has 1,000 credits a month](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_moneyline_clock&utm_content=single_board).
- **1,728 credits** if two independent workflows each make a call every
  check. [Starter has 20,000 credits for $5 monthly](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_moneyline_clock&utm_content=two_calls).
  Two responses can capture different prices.

Include other requests and retries in your budget. [Check current plans](https://parlay-api.com/pricing)
or [review an existing account](https://parlay-api.com/dashboard/billing).

## Compare prices at the same line

The final score is 28–23. Over 50.5 wins and Over 51.5 loses. If your assistant
picks the biggest decimal price labeled “Over”, it can quietly switch bets.

Try this fictional game in Python 3.10+ from the root of a fresh checkout.
It runs offline, with no key or dependencies.

```python
from parlayapi_mcp.lines import best_at_point

def quote(book, total, price):
    return {"key": book, "markets": [{"key": "totals", "outcomes": [
        {"name": "Over", "point": total, "price": price}
    ]}]}

game = {"bookmakers": [quote("A", 50.5, 1.91), quote("B", 50.5, 1.95),
                       quote("C", 51.5, 2.10)]}
main, alternatives = best_at_point(game, "totals")
for row in main + alternatives:
    print(row["name"], row["point"], row["price"], row["bookmaker"])
```

B has the better price for Over 50.5. C is the only quote at 51.5.
The local tool on this branch puts B in `best_per_outcome` and C in
`other_points`. It prefers a line with both sides, then the one with more
books. Check the point explicitly if your model needs a particular line.
For spreads, home −3.5 and away +3.5 belong together.

**Using the local server?** Install this checkout with `python -m pip install .`
in a fresh virtual environment and point your client at that environment's
`parlayapi-mcp` executable. Configure your key privately. The published 0.3.8
package can mix lines. On that version, use `parlayapi_get_odds` and filter
by event, market, side and exact point before comparing prices.

For one real check, ask your assistant to call
`parlayapi_best_line(sport_key="americanfootball_nfl", market="totals")`
once and show the bookmaker and price for each quoted point on one game.
This is a keyed request. The board may have no matching game.

**What would it cost to monitor five Sundays?** Budget four hours per day
on five days in one billing month. Each check requests the US board for one
market, estimated at one credit for the board. Count extra tool calls and retries separately.

| Check interval | Estimated monthly credits | Plan for this workload |
| --- | ---: | --- |
| Every five minutes | 12 × 4 × 5 = 240 | [Start free with 1,000 credits](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_same_line&utm_content=five_minute) |
| Every minute | 60 × 4 × 5 = 1,200 | [Choose Starter at $5/month for 20,000 credits](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_same_line&utm_content=minute) |

[Estimate another schedule](https://parlay-api.com/cost) or [check billing for an existing account](https://parlay-api.com/dashboard/billing).

## How much does one hosted props question cost?

If your client connects to `https://parlay-api.com/mcp/http`, asking for **one row** can cost **3, 6 or 9 credits**. The hosted tool checked on January 1, 2027 applies a team or UTC date filter after reading the board. On a long board it can fetch up to two extra batches of 5,000 rows to find the games you asked for. Each fresh billed read costs three credits. The `limit` controls how many rows you see.

In a test with simulated Toronto data, a short board and a long board each returned one row. The short one took one read and the long one took three. Paste this into Python 3 to compare the schedules offline.

```python
for reads in (1, 3):
    checks = 15 * 20  # 15 checks per night, 20 nights
    charge = 3 * reads
    print("Credits per check:", charge)
    print("Monthly credits:", checks * charge)
    print("Checks left with 100 credits:", 100 // charge)
```

With 100 credits you can afford 33 of the smaller checks or 11 of the larger ones. For a new account with no other usage, the monthly totals work out like this.

- **900 credits** for 300 checks at three credits each. [Free includes 1,000](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_hosted_reads&utm_content=one_read).
- **2,700 credits** for the same 300 checks at nine credits each. [Starter includes 20,000 for $5 a month](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_hosted_reads&utm_content=three_reads).

For an existing account, [check your balance](https://parlay-api.com/dashboard/billing) and reserve room for retries and other jobs. To measure one call, first connect your key privately through the hosted client's authorization settings. Keep it out of chat. If you can spare nine credits, try this prompt.

> Check whether parlayapi_get_props accepts team and limit. If either is missing, stop. Otherwise call it once with `{"sport_key":"basketball_nba","markets":"player_points","team":"Toronto Raptors","limit":1,"offset":0}`. Show credits_charged, incomplete and more when present. If the charge is missing, say unknown. Show the player, game and line if available. Do not retry or fetch another page.

An incomplete response can miss a game. A later offset can reuse saved rows or trigger another paid read. Check the reported charge and your account usage before scheduling. The hosted input list we checked has no `event_id`. The event-specific example below uses the local source instead.

## Did my assistant see every player prop?

You ask for NBA player points. Your assistant shows two rows and says it found no other lines. Was that the whole response, or just the first page?

In the **local source version** of `parlayapi_get_props`, check `page.has_more` alongside the rows. A short list can also come from a failed source. Look for `degraded`, `truncated`, `stale` or `ignored_filters` before drawing conclusions. A false `has_more` only describes the rows the server could read for those filters. Missing counters stay unknown.

### Replay a two-row page offline

Download [the source](https://github.com/JacobiusMakes/parlay-api-mcp/archive/refs/heads/main.zip) and unzip it. From the repository root, run the following in Python 3.10 or later. These fictional response headers go through the same parser as the local tool. No key or install needed.

```python
from parlayapi_mcp.props_page import page_info

headers = {
    "X-Result-Limit": "2", "X-Result-Offset": "0",
    "X-Result-Has-More": "true", "X-Next-Offset": "2",
    "X-Requests-Last": "3", "X-Requests-Remaining": "997",
}
page = page_info(headers, rows=2, limit=2)
cost = page["credits_used"]
print(f"{page['rows']} rows, {cost} credits used, {page['credits_remaining']} remaining")
if page["next_offset"] is not None:
    print("More rows available at offset", page["next_offset"])
for pages in (1, 2):
    checks = 15 * 20
    label = "page" if pages == 1 else "pages"
    print(f"{pages} {label} per check: {cost * checks * pages} credits")
```

### Make one scoped request

For an account-backed check, use [the local Docker setup](../README.md#run-locally-with-docker) built from this checkout. Configure the key privately. Keep it out of chat. This change applies to the local source version. The hosted server and published 0.3.8 package may differ. Give the assistant the following instruction once you have an actual event ID from your project.

> Call parlayapi_get_props once for basketball_nba, markets player_points, bookmakers draftkings, limit 25 and offset 0. Use my event ID for event_id. Ask me for it first if missing. Report rows, warnings, credits used and remaining, and whether there is another page. Stop after this request.

Budget **three credits per page**, even for a small limit. This local source version reads a single page per call. If you need another page, keep the same filters and limit and use the returned `next_offset` only after checking the balance. If more rows are reported without a usable offset, narrow your filters. A changing board can shift rows between requests.

For 15 checks per night on 20 nights, here's what fits if each page costs three credits and the full monthly allowance is available.

- One page each time uses **900 credits**. [Start free with 1,000 credits](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_props_page&utm_content=one_page).
- Two pages each time use **1,800 credits**. [Choose Starter at $5 a month for 20,000 credits](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_props_page&utm_content=two_pages).

Already have a key? [Check billing and usage](https://parlay-api.com/dashboard/billing). Count event lookups, other requests and retries separately in [the calculator](https://parlay-api.com/cost).

[Why did my props check stop with one credit left?](remaining-credits.md) Read the per-sport totals locally and budget for complete refreshes before restarting.

## NBA moneyline rows

Suppose your assistant says three books have a price on the home team.
Which three? Use this example to see the actual bookmaker keys and both
team prices before asking a model to summarize them.

**What if the assistant checks every five minutes?** One US pregame NBA
moneyline request costs one credit. Six hours a day for 30 days means
12 × 6 × 30 = 2,160 credits.
[Check the schedule against monthly plans](https://parlay-api.com/playground?sport=basketball_nba&markets=h2h&interval=5&hours=6&days=30&live=0&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_price_rows&utm_content=five_minutes#plan)
or change the interval to 15 minutes for 720 credits, within Free if
your remaining usage fits. Include extra calls and retries in your own
estimate. The example doesn't schedule any requests.

### Run the example offline

Save the Python block as `nba_rows.py`. Run `python -I nba_rows.py` for a
fictional example using only the standard library. Two books list the
game. Only one has both prices. The other has a missing away price, so the
example prints `null` there. Each output line is a JSON object you can
load into a table. You get one row per moneyline market, even if a book
appears more than once.

```python
import asyncio
import json
import math
import os
import sys

def label(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Missing game, team or book identifier")
    return value

def rows(events):
    for game in events:
        home, away = label(game["home_team"]), label(game["away_team"])
        if home == away or game.get("sport_key") != "basketball_nba":
            raise ValueError("Check the game identity")
        for book in game["bookmakers"]:
            for market in book["markets"]:
                if market["key"] != "h2h":
                    continue
                prices = {}
                for side in market["outcomes"]:
                    name, price = side["name"], side.get("price")
                    if name not in (home, away) or name in prices:
                        raise ValueError("Check the outcome names")
                    if price is not None and not (
                        type(price) in (float, int) and math.isfinite(price) and price > 1
                    ):
                        raise ValueError("Expected decimal prices")
                    prices[name] = price
                yield dict(event=label(game["id"]), book=label(book["key"]), market="h2h",
                           home=home, home_price=prices.get(home),
                           away=away, away_price=prices.get(away),
                           market_time=market.get("last_update"))

async def fetch(key):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    params = StdioServerParameters(
        command=sys.executable, args=["-I", "-m", "parlayapi_mcp"],
        env={"PARLAYAPI_BASE_URL": "https://parlay-api.com",
             "PARLAYAPI_KEY": key, "PARLAY_API_KEY": ""},
    )
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            reply = await client.call_tool("parlayapi_get_odds", {
                "sport_key": "basketball_nba", "regions": "us",
                "markets": "h2h", "odds_format": "decimal",
            })
    result = reply.model_dump(mode="json", by_alias=True)
    if result.get("isError"):
        raise SystemExit("Odds call failed. Check the account before retrying.")
    data = result.get("structuredContent")
    if not isinstance(data, dict) or not isinstance(data.get("events"), list):
        raise SystemExit("Unexpected tool output. Event count unknown.")
    return data["events"]

if sys.argv[1:] == ["--account"]:
    key = os.environ.get("PARLAYAPI_KEY", "").strip()
    if not key:
        raise SystemExit("Set PARLAYAPI_KEY privately before running.")
    dashboard = os.environ.get("PARLAY_API_KEY", "").strip()
    if dashboard and dashboard != key:
        raise SystemExit("PARLAYAPI_KEY and PARLAY_API_KEY differ. Keep only the intended key.")
    events = asyncio.run(fetch(key))
elif not sys.argv[1:]:
    sides = [{"name": "Comets", "price": 2.20}, {"name": "Owls", "price": 1.71}]
    events = [{"id": "demo-17", "sport_key": "basketball_nba",
               "home_team": "Comets", "away_team": "Owls",
               "bookmakers": [
                   {"key": "demo_a", "markets": [{"key": "h2h", "outcomes": sides}]},
                   {"key": "demo_b", "markets": [{"key": "h2h", "outcomes": [
                       {"name": "Comets", "price": 2.25}]}]},
               ]}]
else:
    raise SystemExit("Use no arguments for the demo or --account for one odds call.")

try:
    table = list(rows(events))
except (KeyError, TypeError, ValueError, OverflowError):
    raise SystemExit("Check the event, bookmaker and price fields. No rows exported.")
if not events:
    print("No matching events in this response.", file=sys.stderr)
elif not table:
    print("Events returned without moneyline rows.", file=sys.stderr)
for row in table:
    print(json.dumps(row, allow_nan=False))
```

### Make one metered request

Use a private terminal with Python 3.11 or later. [Get a key](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_price_rows&utm_content=first_key)
if you need one. Set `PARLAYAPI_KEY` through your private environment
manager, outside your code, command history and chat. This example requires
that exact name for a metered call. If `PARLAY_API_KEY` is also set to a
different key, the example stops. Keep only the intended account active
in this terminal. [Check the balance](remaining-credits.md#how-many-full-checks-can-i-still-run)
in the same terminal before you run the odds request.

Install the tested
versions in a virtual environment, then run the last line once.

```sh
python -m pip install 'parlayapi-mcp==0.3.8' 'mcp==2.1.1'
python -I nba_rows.py --account
```

This starts a separate local MCP session and requests US NBA pregame
moneylines once. Budget one credit for this request, even if the board is
empty. This example asks for one region. The number of books in the response doesn't multiply the charge. Naming specific books changes the calculation below.
A missing market timestamp stays null. Check the original response for
suspensions and quote age before comparing. These rows cannot establish
that prices were available simultaneously.

## What does the eleventh book cost?

You ask for NBA moneylines in the US and get 11 books back. That can cost **one credit**. Ask for those same 11 books by name and the estimate jumps to **two credits**, even if only eight return prices.

On `GET /v1/sports/basketball_nba/odds`, supplying `bookmakers` replaces the region filter. Each group of up to ten requested names counts once per billable market. If one region already covers your shortlist, ask for that region and filter the response locally. Check the actual games for missing books first.

### Which schedule fits?

Suppose ten books power your scoreboard and you use the eleventh to check a particular price. Over 30 days of eight-hour shifts, you have 14,400 minutes to cover.

| NBA moneyline schedule | Monthly credits | Smallest plan by credits |
| --- | ---: | --- |
| All 11 by name every 30 minutes | 960 | [Free · 1,000 credits](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_book_budget&utm_content=eleven_30m) |
| One US region every minute | 14,400 | [Starter · $5/month](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_book_budget&utm_content=region_1m) |
| Ten by name every minute, eleventh separately every five | 17,280 | [Starter · $5/month](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_book_budget&utm_content=split_5m) |
| All 11 by name every minute | 28,800 | [Pro · $20/month](https://parlay-api.com/signup?tier=pro&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_book_budget&utm_content=eleven_1m) |

At 14,400 checks, asking for the eleventh book separately every fifth minute adds 2,880 calls. The split schedule leaves 2,720 of Starter’s 20,000 credits. **Keep the slower quote out of same-minute comparisons.** If you need all eleven in one response each minute, check whether the regional request is enough first. Pro’s 100,000 credits also cover adding spreads to the eleven-name request at 57,600 credits a month.

These are ceilings for the listed schedule alone, assuming every check is billable at the preview rate, one request per check for each group. Count retries, extra pages and other usage separately. [Adjust the schedule](https://parlay-api.com/cost) or [check current prices in USD](https://parlay-api.com/pricing).

### Preview five alternatives in one call

Run this in Python 3.8 or newer. It sends one public, zero-credit request to the cost preview. No key, odds calls or polling. Edit the names to match your project, keeping ten in the first group and one in the second. A quote describes the cost of the request. It cannot confirm coverage.

```python
import json
from urllib.request import Request, urlopen

books = "draftkings,fanduel,betmgm,caesars,betrivers,bovada,bet365,fanatics,hardrock,ballybet,parx".split(",")
path = "/v1/sports/basketball_nba/odds"
minutes = 8 * 60 * 30
cases = [
    ("US region", [], "h2h"),
    ("First ten", books[:10], "h2h"),
    ("All eleven", books, "h2h"),
    ("Eleventh alone", books[10:], "h2h"),
    ("Eleven with spreads", books, "h2h,spreads"),
]
batch = []
for label, names, markets in cases:
    query = {"regions": "us", "markets": markets}
    if names:
        query["bookmakers"] = ",".join(names)
    batch.append({"method": "GET", "path": path, "query": query})

preview = Request("https://parlay-api.com/v1/meta/batch-quote",
                  data=json.dumps({"requests": batch}).encode(),
                  headers={"Content-Type": "application/json"})
with urlopen(preview, timeout=15) as response:
    result = json.load(response)

rows = result["per_request"]
if result["errors"] or len(rows) != len(cases):
    raise SystemExit("Incomplete preview. Check the request list.")
rates = {}
for i, row in enumerate(rows):
    cost = row["estimated_credits"]
    if (row["index"] != i or row["path"] != path or row["method"] != "GET"
            or type(cost) is not int or cost <= 0):
        raise SystemExit("Check the quote before budgeting.")
    rates[cases[i][0]] = cost
for label, rate in rates.items():
    print(label, rate, "per check,", f"{minutes * rate:,}", "per month at one per minute")
split = minutes * rates["First ten"] + (minutes // 5) * rates["Eleventh alone"]
print("First ten every minute plus the eleventh every five minutes", f"{split:,}")
```

On December 29, 2026 the preview returned **1, 1, 2, 1 and 4 credits** in that order. The batch total adds all five alternatives together. Use the individual estimates for your schedule.

The same filters apply to the local Python `parlayapi_get_odds` tool, which passes them to the sport odds route. A hosted assistant can make extra calls to read more pages. [Check what it charged](odds-page-cost.md). For event-specific odds, historical data or props, preview the exact route separately.

### Canada

For [NHL moneylines](https://parlay-api.com/tools/nhl-odds-canada?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_book_nhl_ca&utm_content=league_example), change the path to `/v1/sports/icehockey_nhl/odds`. Compare one region with two by changing `us` to `us,ca` and reading the first result. The four named lists override the region setting.

Pour [les cotes de la LNH](https://parlay-api.com/tools/cotes-lnh?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_book_lnh_ca&utm_content=league_example), remplacez le chemin par `/v1/sports/icehockey_nhl/odds`. Passez de `us` à `us,ca` et comparez le premier résultat. Pour les quatre autres, la liste des bookmakers remplace les régions.

### España

Para LaLiga, sigue el [ejemplo de 1X2 con la Premier League](https://parlay-api.com/tools/cuotas-futbol-1x2?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_book_laliga_es&utm_content=league_example). En el cálculo de créditos de arriba usa `/v1/sports/soccer_spain_la_liga/odds` y la región `eu`. Mira el primer resultado. Local, empate y visitante forman un solo mercado `h2h`. Comprueba que el partido tenga las tres cuotas antes de compararlas.

### Brasil

Para o Brasileirão, siga o [exemplo de 1X2 com a Premier League](https://parlay-api.com/tools/odds-futebol-1x2?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_book_brasileirao_br&utm_content=league_example). Na estimativa de créditos acima, use `/v1/sports/soccer_brazil_campeonato/odds` e a região `br`. Veja o primeiro resultado. Vitória do mandante, empate e vitória do visitante fazem parte de um único mercado `h2h`. Confira se as três cotações aparecem para o jogo.
