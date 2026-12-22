# Check one sport on the public board

Does the board currently list the sport your project needs? The public MCP tool returns sport keys and event counts. This check uses the installed server, makes one public data request and works without an account, API key or language model.

To check another league, [find its sport key](https://jacobiusmakes.github.io/parlayapi-notebooks/league-key-finder/), select **Load public board** and search by name. Copy the key and replace `basketball_nba` in the example below. The two requests can return different counts if the board changes.

Already have the event count? [Turn one NBA odds response into bookmaker rows](#nba-moneyline-rows) and see the monthly cost of checking every five minutes.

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
that exact name and ignores the alternate key variable. Install the tested
versions in a virtual environment, then run the last line once.

```sh
python -m pip install 'parlayapi-mcp==0.3.8' 'mcp==2.1.1'
python -I nba_rows.py --account
```

This starts a separate local MCP session and requests US NBA pregame
moneylines once. Budget one credit for this request, even if the board is
empty. The number of returned books doesn't multiply the charge.
A missing market timestamp stays null. Check the original response for
suspensions and quote age before comparing. These rows cannot establish
that prices were available simultaneously.
