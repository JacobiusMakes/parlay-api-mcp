# NBA player points · Did your AI just grade a refund as a loss?

[Português do Brasil](pontos-nba.md)

Your player finishes with 40. Your app says “Over 40 lost.” How many losses in your backtest are really refunds?

Here’s a **fictional** full-game points line from the [public NBA sample](https://parlay-api.com/v1/sandbox/sports/basketball_nba/props?markets=player_points) on December 28, 2026. The sample changes. These are the fields you need to replay this case.

```json
{
  "player": "Sandbox Tatum",
  "market_key": "player_points",
  "period": "FULL",
  "line": 40.0,
  "over_price": 120,
  "under_price": -140,
  "is_sandbox": true
}
```

## Paste this and the row into your assistant

> Work offline. Assume an eligible player, a final official points total and a rule that refunds a tie on a straight bet. For $10 on the Over, show profit and total returned for 39, 40 and 41 points. If I change only the line to 40.5, which result changes? If over_price is missing, can you calculate the payout for 41 from under_price? Don't request a key or fetch anything.

**Check the answer.** At 39 you lose $10 and get $0 back. At 40 you get your $10 back for zero profit. At 41 you make $12 and get $22 back. Moving the line to 40.5 turns only the refund into a loss. The Under price alone tells you nothing exact about the Over payout.

## Run the check locally with Python 3

Each row shows the line, points scored, net profit and total returned, in that order.

```python
from decimal import Decimal

def profit(points, line, over_price):
    if points is None or line is None or over_price is None:
        return None
    if abs(over_price) < 100:
        raise ValueError("Invalid American odds")
    if points == line:
        return 0
    if points < line:
        return -10
    if over_price < 0:
        return Decimal(1000) / abs(over_price)
    return Decimal(10) * over_price / 100

for line in (40, 40.5):
    for points in (39, 40, 41):
        net = profit(points, line, 120)
        print(line, points, net, 10 + net)
assert profit(41, 40, None) is None
```

Use the actual settlement rules for your book, including overtime and player eligibility. Leave an unresolved result ungraded. When saving another observation, keep the event, player, book, market, period, side, line, available selection ID and timestamp. A move from 40 to 40.5 belongs on a separate line.

[Already low on credits?](remaining-credits.md) Check NBA props and game odds spending separately before requesting another page.

## Try one player points request

[Open the NBA quickstart](https://parlay-api.com/player-props-api?utm_source=github&utm_medium=mcp_guide&utm_campaign=nba_points_mcp_en&utm_content=quickstart#quickstart) in another tab. Keep the key in your terminal. The first command checks coverage for zero credits. A positive row count still leaves the player, side and price to check. Run the second command once for one page (3 credits even if empty). Check the usage headers and stop. If the player is missing, report “absent from this page” and review the filters before spending more.

For **30 nights of six hours each**, one page per hourly check costs 180 × 3 = **540 credits**. [Free includes 1,000 per month](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=nba_points_mcp_en&utm_content=free). If your dashboard needs a refresh every two minutes, 5,400 pages cost **16,200 credits**. [Starter includes 20,000 for US$5 a month](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=nba_points_mcp_en&utm_content=starter). A second page every time doubles that to 32,400. Count other billable calls and retries against the same balance. [Check plans](https://parlay-api.com/pricing?utm_source=github&utm_medium=mcp_guide&utm_campaign=nba_points_mcp_en&utm_content=plans).
