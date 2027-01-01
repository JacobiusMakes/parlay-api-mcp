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

Using the hosted HTTP server? [Count the credits on follow-up pages](odds-page-cost.md) before you multiply every tool call by the same rate.

## When only some checks are shared

Suppose the scoreboard, alert and recap all need the same NBA moneylines every minute for six hours. Your logs show **206 minutes** when one call served all three readers. For the remaining 154 minutes each reader called separately. That's 206 + 154 × 3 = **668 calls a night**. At one credit per call, 30 nights use **20,040 credits**.

Can you fit the same refresh rate into 20,000 credits? Share **one more check each night**. Two fewer calls per night save 60 credits across the month.

Run these from the repository root with Python 3.10 or later. All three commands run offline.

```sh
python3 examples/agent_budget.py --shared-checks 206
python3 examples/agent_budget.py --shared-checks 207
python3 examples/agent_budget.py --minutes 15 --shared-checks 20 --budget 1000
```

Read the **Mixed** line for your schedule. The calculator link shows what happens if you share every check. At 206 shared checks, using that link alone would leave 9,240 credits out of your estimate.

| Checks shared each night | Calls per night | Monthly credits | Smallest full monthly allowance that fits |
| --- | ---: | ---: | --- |
| 20 of 24, every 15 minutes | 32 | 960 | [Free](https://parlay-api.com/signup?utm_source=github&utm_medium=example&utm_campaign=mcp_partial_sharing&utm_content=free_20) |
| 207 of 360, every minute | 666 | 19,980 | [Starter monthly](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=example&utm_campaign=mcp_partial_sharing&utm_content=starter_207) |
| 206 of 360, every minute | 668 | 20,040 | [Pro monthly](https://parlay-api.com/signup?tier=pro&billing_interval=month&utm_source=github&utm_medium=example&utm_campaign=mcp_partial_sharing&utm_content=pro_206) |

The Starter example leaves just 20 credits. Set `--budget` to what remains for this job after reserving room for retries and other work. Already have a key? [Review billing](https://parlay-api.com/dashboard/billing) before changing plans.

Count a shared check only when all readers used one response within the same authorized workflow. The estimate repeats the same counts every active day. If two readers share while a third calls independently, count the actual two calls for that check separately in your own totals. To look at the response before budgeting, [run the NBA example](first-board-check.md#nba-moneyline-rows).

## How many player props pages fit?

For [hosted player props](first-board-check.md#how-much-does-one-hosted-props-question-cost), enter the number of billed reads in `--props-pages`. One question with a team or date filter can take three reads even when the answer shows a single row.

You have one NBA board running every minute and want to add a player points alert. How often does that alert need a second page? That can decide which plan fits.

For six hours on each of 30 nights, one shared US moneyline request per minute uses **10,800 credits**. A separate props check every five minutes adds 2,160 requests for the first page alone. Each [successful props page](https://parlay-api.com/docs) costs three credits. On Starter, that leaves room for **906 more pages**. The 907th would put the estimate one credit over 20,000.

Try both sides of that limit, or put in your own page count.

```sh
python3 examples/agent_budget.py --props-pages 3066
python3 examples/agent_budget.py --props-pages 3067
```

Read the **Shared** line if your app fetches game odds once per refresh. The totals include every props page you enter. The calculator link only carries the game odds schedule.

- **Occasional checks** · Moneylines every 15 minutes plus three props pages per night use 720 + 270 = **990 credits**. [Free, 1,000 credits](https://parlay-api.com/signup?utm_source=github&utm_medium=example&utm_campaign=mcp_combined_budget&utm_content=occasional).
- **One page per check** · Minute-by-minute moneylines plus 2,160 props pages use **17,280 credits**. [Starter, $5 a month](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=example&utm_campaign=mcp_combined_budget&utm_content=one_page) leaves 2,720 credits.
- **A second page half the time** · The same schedule with 3,240 total pages uses **20,520 credits**. [Pro, $20 a month](https://parlay-api.com/signup?tier=pro&billing_interval=month&utm_source=github&utm_medium=example&utm_campaign=mcp_combined_budget&utm_content=half_second) includes 100,000 credits.

```sh
python3 examples/agent_budget.py --minutes 15 --props-pages 90 --budget 1000
python3 examples/agent_budget.py --props-pages 2160 --budget 20000
python3 examples/agent_budget.py --props-pages 3240 --budget 100000
```

Use the **total number of billable pages across all readers for the whole period**, including first pages and any billed retries. Only the game odds calls change between sharing scenarios. [Check a partial props response](first-board-check.md#did-my-assistant-see-every-player-prop) before assuming a page covers all players.

Partway through a month? Use the remaining active days, future pages and credits still available for this job. Leave room for other calls. [Review billing](https://parlay-api.com/dashboard/billing) or [compare current plans](https://parlay-api.com/pricing). These estimates cover credit use only. Check your account's access and rate limits separately.

## Count the requests your agent actually makes

Here is the local server's tool name and argument shape for one refresh.

```json
{"name": "parlayapi_get_odds", "arguments": {"sport_key": "basketball_nba", "regions": "us", "markets": "h2h", "odds_format": "decimal"}}
```

1. Inspect one run in your client. Count calls to this tool for the same account, time and arguments. Do not paste logs, keys or customer data into the calculator.
2. Let the calling application request the snapshot once. Give each authorized step the result and observation time. Keep different customers, credentials, permissions, selections and observation times separate.
3. Check the next run. If three requests still appear, budget for three. The server does not combine calls for you.

**Fewer calls can still cost the same.** A request for three billable markets in one region costs three credits, as do three separate one-market requests. Reusing identical work is where the savings come from. A requested market can be billable even if it has no prices. Add retries and any extra calls separately. This game odds example excludes props, historical data, bookmaker filters and model token costs.

For a different schedule, try two readers checking NFL moneylines, spreads and totals every five minutes on four Sundays.

```sh
python3 examples/agent_budget.py --league nfl --markets h2h spreads totals --minutes 5 --hours 4 --days 4 --readers 2 --budget 576
```

That is 192 shared calls at three credits each, exactly 576. There is no room for retries in that budget. A regular schedule requires your own application or scheduler. The configured MCP client needs a private API key to make real calls.
