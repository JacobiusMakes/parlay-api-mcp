# How many odds API credits will my MCP workflow use?

A scoreboard, an alert rule and a recap writer all need the same NBA moneylines at 7 p.m. Let each ask the server separately and you can pay three times for the same work. If the three steps belong to one private workflow and need the same snapshot, fetch it once and pass the result to each step.

## Try the numbers without a key

From the repository root, run these examples with Python 3.10 or later. The [planner](../examples/agent_budget.py) uses the standard library. It prints a proposed tool call and a link. It never runs the tool or reads credentials.

```sh
python3 examples/agent_budget.py
python3 examples/agent_budget.py --minutes 15 --budget 1000
```

Both examples use one US region and one moneyline market for six hours a night on 30 nights. The first check is at the start of the window. The end is excluded.

| Refresh | Three separate calls per refresh | One shared call per refresh | Credits avoided |
| --- | ---: | ---: | ---: |
| [Every minute](https://jacobiusmakes.github.io/parlayapi-collections/odds-api-cost/#schedule-v1/nba/1/6/30/1/h2h) | 32,400 | 10,800 | 21,600 |
| [Every 15 minutes](https://jacobiusmakes.github.io/parlayapi-collections/odds-api-cost/#schedule-v1/nba/15/6/30/1/h2h) | 2,160 | 720 | 1,440 |

Each link opens the **shared** schedule. The one-minute job fits a 20,000-credit budget with 9,200 left for other work. The 15-minute job fits 1,000 credits but can miss changes between checks. [Compare current plans](https://parlay-api.com/pricing) before choosing. Your budget in the script is a planning input. It does not enforce a spending limit. The calculator opens a pregame REST project. The link carries the schedule and markets. Your custom credit limit stays in the script. The MCP tool uses its own defaults for event selection. Check the returned events before using a price.

## Count the requests your agent actually makes

Here is the local server's tool name and argument shape for one refresh.

```json
{"name": "parlayapi_get_odds", "arguments": {"sport_key": "basketball_nba", "regions": "us", "markets": "h2h", "odds_format": "decimal"}}
```

1. Inspect one run in your client. Count calls to this tool for the same account, time and arguments. Do not paste logs, keys or customer data into the calculator.
2. Let the calling application request the snapshot once. Give each authorized step the result and observation time. Keep different customers, credentials, permissions, selections and observation times separate.
3. Check the next run. If three requests still appear, budget for three. The server does not combine calls for you.

**Fewer calls can still cost the same.** A request for three billable markets in one region costs three credits, as do three separate one-market requests. Reusing identical work is where the savings come from. A requested market can be billable even if it has no prices. Add retries and any extra calls separately. This example excludes props, historical data, bookmaker filters and model token costs.

For a different schedule, try two readers checking NFL moneylines, spreads and totals every five minutes on four Sundays.

```sh
python3 examples/agent_budget.py --league nfl --markets h2h spreads totals --minutes 5 --hours 4 --days 4 --readers 2 --budget 576
```

That is 192 shared calls at three credits each, exactly 576. There is no room for retries in that budget. A regular schedule requires your own application or scheduler. The configured MCP client needs a private API key to make real calls.
