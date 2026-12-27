# My assistant picked Pro. Did I need it?

Say you track three NBA markets in two regions for three hours per game
night. At one check a minute, a single extra night can take you from
$5 to $20 a month.

## Check the plan before asking for a link

The Python MCP tool `parlayapi_checkout_link` defaults to **Pro** if the
assistant leaves out `tier`. That default has no idea how often your code
runs. For Starter, the argument is `"tier": "starter"`. If you're checking
prices, use `parlayapi_get_pricing` instead. You don't need to give it your
email or API key.

Paste this into a connected assistant to check the example without creating
an account, requesting a checkout link or sending an email.

> Call only parlayapi_get_pricing once with no arguments. If pricing is missing,
> stop. For NBA moneylines, spreads and totals in the US and UK together, budget
> six credits per successful combined odds request. Assume one request a minute
> for three hours on 18 nights in a billing month. How many credits would I
> have left on Starter? Would a 19th night fit? Show the arithmetic and the
> least expensive monthly plan with enough credits in each case. Stop after
> the comparison.

### Check the answer in Python

This example makes no requests. Change the number of nights or minutes
between checks to match your schedule.

```python
from math import ceil

def monthly_credits(nights, minutes):
    checks_per_night = ceil(180 / minutes)
    return nights * checks_per_night * 3 * 2  # markets × regions

for nights, minutes in [(18, 20), (18, 1), (19, 1)]:
    used = monthly_credits(nights, minutes)
    print(f"{nights} nights, every {minutes} min: {used:,} credits")
```

The standard [odds request](https://parlay-api.com/limits) here uses
`basketball_nba`, `markets=h2h,spreads,totals` and `regions=us,uk` with no
bookmaker filter. Each check costs six credits. Start at the beginning of
the window and stop before the three-hour mark. This assumes one shared
request per check and no other usage, extra calls or billed retries.

| Schedule | Monthly credits | Smallest monthly plan by credits |
| --- | ---: | --- |
| 18 nights, every 20 minutes | 972 | [Free · 1,000 credits](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_plan_choice&utm_content=twenty_minutes) |
| 18 nights, every minute | 19,440 | [Starter · $5 for 20,000](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_plan_choice&utm_content=eighteen_nights) |
| 19 nights, every minute | 20,520 | [Pro · $20 for 100,000](https://parlay-api.com/signup?tier=pro&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_plan_choice&utm_content=nineteen_nights) |

After 18 nights on Starter, the 560 credits left cover 93 more six-credit
checks. The 19th night needs 180. Check [current pricing](https://parlay-api.com/pricing)
and the available markets for your project before choosing.

### Already have an account?

Open [billing](https://parlay-api.com/dashboard/billing) for the existing
account. If you prefer an assistant, confirm the exact plan and authorize
the link request separately. Check the plan, billing interval and price on
the checkout page before paying. Keep keys and private login links out of chat.

A matching account key can return a checkout URL. The email flow can
acknowledge a request without confirming delivery. Neither response proves
that a subscription is active.

This repository's Python server now rejects an explicitly blank or unknown
tier locally. The published 0.3.8 package can pass an empty string through.
Always specify the chosen paid tier, including on other clients and hosted
servers. Free signup needs no checkout request.
