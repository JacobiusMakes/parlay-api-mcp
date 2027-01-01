# ParlayAPI MCP server: sports odds and player props for AI assistants

mcp-name: io.github.JacobiusMakes/parlayapi

An MCP server that lets Claude Code, Cursor, VS Code and other MCP clients read moneylines, spreads, totals and player props from about 30 sportsbooks, exchanges and fantasy apps (including DraftKings, FanDuel, PrizePicks and Underdog) through [ParlayAPI](https://parlay-api.com).

**Price:** Free 1,000 credits a month, no card. Starter is $5 a month for 20,000 credits ([all plans](https://parlay-api.com/pricing)). Budget 1 credit for a moneyline board in one region, 3 per billed player props read and 10 for an arbitrage scan. [Naming an eleventh book can double the board cost. Check your list without a key.](docs/first-board-check.md#what-does-the-eleventh-book-cost)

**Why did one result cost nine credits?** A team or date filter can make the hosted tool read several batches. [Check the cost of one Toronto player search](docs/first-board-check.md#how-much-does-one-hosted-props-question-cost) before scheduling it.

[Cuotas de LaLiga en español](docs/cuotas-laliga.md) · ¿Por qué la demo devuelve un error 400 si la liga está en el catálogo? Prueba el cálculo 1X2 sin clave y prepara una consulta para tu asistente.

**Would your assistant switch bets?** A 28–23 game settles Over 50.5 and Over 51.5 differently. [Run the offline comparison and price a five-Sunday monitor](docs/first-board-check.md#compare-prices-at-the-same-line). The fix is in this checkout. The 0.3.8 package can mix lines.

**[Did my assistant pick the right plan?](https://github.com/JacobiusMakes/parlay-api-mcp/blob/main/docs/choose-a-plan.md#check-the-plan-before-asking-for-a-link)** The Python checkout tool defaults to Pro when the plan is omitted. Compare 18 and 19 NBA nights with a pricing-only prompt before asking for a link.

**Only one credit left?** [Check which requests spent the balance](docs/remaining-credits.md) and how many complete NBA refreshes you can still run. Includes an offline example, [Brasil](docs/remaining-credits.md#brasil), [España](docs/remaining-credits.md#españa) and [Québec](docs/remaining-credits.md#québec).

## Claude Code

**Check the connection before getting a key.** In a project where you haven’t already configured `parlayapi`, add the hosted server for this project only.

```sh
claude mcp add --scope local --transport http parlayapi https://parlay-api.com/mcp/http
```

Start a fresh Claude Code session here and try this prompt.

> Call only `parlayapi_get_pricing` once with no arguments. Show the Free and Starter rows with monthly credits and prices in USD. If the call fails, show the error and stop.

### How many NBA checks fit?

Say you’re checking US NBA odds once a minute for two hours on eight nights a month. That’s **960 requests** either way. Adding spreads to each request changes the budget.

| Markets per request | Monthly credit budget | Smallest plan by credits |
| --- | ---: | --- |
| Moneyline | 960 | [Free · 1,000 credits](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=claude_nba_setup&utm_content=moneyline) |
| Moneyline and spreads | 1,920 | [Starter · $5/month for 20,000 credits](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=claude_nba_setup&utm_content=with_spreads) |

Budget one credit per market for one region, one odds call per check. Extra calls, pages and retries can use more. The example assumes no other usage. [Edit your schedule](https://parlay-api.com/cost) or [check your existing balance](https://parlay-api.com/dashboard/billing).

[Did those 80 extra pages take you over Free?](docs/odds-page-cost.md) Run the offline Python check on 1,040 hosted tool calls. Includes [LNH en français](docs/odds-page-cost.md#lnh) and [LaLiga en español](docs/odds-page-cost.md#laliga).

### Connect a key privately

For hosted odds and props, Claude Code must send a Bearer header. Set `PARLAY_API_KEY` privately in the environment that starts Claude Code. Keep the key out of commands, prompts and project files.

If you added the keyless entry above, remove just that entry with `claude mcp remove --scope local parlayapi` in the same project. In Bash or zsh, run this with the **single quotes intact**. Claude Code resolves the variable when it connects.

```sh
claude mcp add --scope local --transport http parlayapi https://parlay-api.com/mcp/http --header 'Authorization: Bearer ${PARLAY_API_KEY}'
```

Restart Claude Code with the variable set. For one metered check, try this prompt.

> Call only `parlayapi_get_odds` once with `{"sport_key":"basketball_nba","markets":"h2h","regions":"us"}`. Show one game with a team, sportsbook and price if available. If the page is empty or the call fails, say so and stop. Do not retry or fetch another page.

Public pricing and discovery work without a key. Signup, emailed login links, checkout links and saved book preferences are separate actions. Authorize them individually.

## Cursor

Put this in `.cursor/mcp.json` (or `~/.cursor/mcp.json`) and set `PARLAYAPI_KEY` in your environment:

```json
{
  "mcpServers": {
    "parlayapi": {
      "url": "https://parlay-api.com/mcp/http",
      "headers": { "Authorization": "Bearer ${env:PARLAYAPI_KEY}" }
    }
  }
}
```

## VS Code

Put this in `.vscode/mcp.json`. VS Code asks for the key once and stores it:

```json
{
  "inputs": [
    { "type": "promptString", "id": "parlayapi-key", "description": "ParlayAPI key", "password": true }
  ],
  "servers": {
    "parlayapi": {
      "type": "http",
      "url": "https://parlay-api.com/mcp/http",
      "headers": { "Authorization": "Bearer ${input:parlayapi-key}" }
    }
  }
}
```

## Five questions to ask

The answers are shortened from real responses read on December 23, 2026 between 19:40 and 19:55 UTC. Prices move, so yours will differ.

**1. Which sports have events on the board right now?** (no key needed)
> NBA 70, NFL 81, NHL 34, NCAA football 92, NCAA basketball 15, table tennis 135, and more.

**2. Compare tonight's NBA moneylines at DraftKings and FanDuel, in American odds.**
> Hawks vs Pistons: DraftKings -142 / +119, FanDuel -142 / +120. Celtics vs Trail Blazers: DraftKings -463 / +358, FanDuel -450 / +350.

**3. What are Jamal Murray's points lines on PrizePicks and Underdog?**
> Standard line 24.5 on both. PrizePicks also lists other lines, such as 19.5 and 23.5.

**4. What are the spread and total for Nuggets at Lakers tonight at DraftKings and FanDuel?**
> Lakers -3.5: DraftKings -111, FanDuel -110. Total 234.5: over -108, under -112 at both.

**5. What do the plans cost?** (no key needed)
> Free $0 for 1,000 credits a month, Starter $5 for 20,000, Pro $20 for 100,000, Business $40 for 1,000,000.

[40 points on an Over 40 line](docs/nba-player-points.md) · [O que acontece se o jogador fizer exatamente 40 pontos?](docs/pontos-nba.md)

[Which NHL games are on tonight?](docs/nhl-canada.md) · [Quels matchs de la LNH ce soir ?](docs/nhl-canada.md#quels-matchs-de-la-lnh-ce-soir)

A UTC date filter drops four of five games in this sample. Check the new Vancouver time offset and compare the cost of running a dashboard in two cities.

Name the sport, bookmakers and player in your question. Unfiltered odds and props responses can be too large for an assistant to read.

## What it does not have

- No live Pinnacle odds. A delayed pregame feed, `pinnacle_delayed`, is returned when requested on its own.
- bet365 and Caesars are partial: pregame lines and some props, no in-play.
- No Kalshi game prices for NBA, NFL, NHL or college games.
- The local package here has no tool for historical odds or closing lines. The hosted server at `https://parlay-api.com/mcp/http` has `parlayapi_closing_lines` (closing prices of past games: your key, 10 credits for a call that finds rows, as far back as your plan reads). For other history use the [REST API](https://parlay-api.com/historical-odds-api).
- It places no bets. Each price carries its own update time, and age differs by bookmaker.
- The MIT license covers this code. Use of API data follows the [Terms](https://parlay-api.com/terms).

## First connection

Use the public board to check whether it currently lists the sport your project needs. A hosted MCP client can connect to `https://parlay-api.com/mcp/http` using Streamable HTTP with authentication left empty. A local client can use the keyless configuration below.

[Find the sport key for your league](https://jacobiusmakes.github.io/parlayapi-notebooks/league-key-finder/) before connecting a client. Search a dated example or load the public board, then copy a prompt for the exact key. Similar names such as `table_tennis` and `tabletennis` can identify separate rows.

For a first request, [check one sport on the public board](docs/first-board-check.md). The guide includes a runnable Python example and a prompt for your MCP client. Both use one public tool without an API key. To test how an assistant handles missing evidence before connecting a feed, [grade six sports data answers offline](docs/grade-odds-answers.md). For a team review, [run the sports data evidence workshop](examples/answer_checks/workshop/README.md) with a workflow, documentation or approval task.

**Which games have prices at both books?** A board count alone cannot tell you. [Check DraftKings and FanDuel in one public NBA sample](https://jacobiusmakes.github.io/parlayapi-collections/two-books/) without an account. If the fields fit your project, [get a free API key and start with NBA moneylines](https://parlay-api.com/signup?next=%2Fplayground%3Fsport%3Dbasketball_nba%26markets%3Dh2h%23project&utm_source=github&utm_medium=repository&utm_campaign=mcp_setup&utm_content=board_to_price). Keep your key out of the chat.

[Turn a single NBA response into bookmaker rows in Python](docs/first-board-check.md#nba-moneyline-rows). Run the fictional example offline, then use the same code for one private NBA moneyline call. Missing team prices stay null.

If a sportsbook shows a recent poll, [check what that clock measures](docs/source-quality-inspector.md). Use MCP Inspector to capture a public source report and open it in the browser reader to compare poll and archive-write ages.

Already using sportsdata-mcp? [Try the ParlayAPI provider](docs/sportsdata-provider.md) to inspect one NBA quote or check the date range for an archive source. Both tools work without a key.

**Do three agents need three odds calls?** Suppose a scoreboard, an alert and a recap all need the same US NBA moneylines. Check once a minute for six hours on 30 nights. Three separate calls per minute use **32,400 credits**. If your app calls `parlayapi_get_odds` once per minute and shares that snapshot within the same private workflow, it uses **10,800**.

[Run the local budget check](https://github.com/JacobiusMakes/parlay-api-mcp/blob/main/docs/agent-budget.md) or [edit the NBA schedule](https://jacobiusmakes.github.io/parlayapi-collections/odds-api-cost/#schedule-v1/nba/1/6/30/1/h2h) without a key. The shared schedule fits [Starter monthly](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=repository&utm_campaign=mcp_shared_nba&utm_content=starter_monthly), leaving **9,200 of 20,000 credits** for retries and other calls. Your app schedules the checks. The server counts each request separately.

What if the three readers only share part of the night? [Try 206 versus 207 shared checks](https://github.com/JacobiusMakes/parlay-api-mcp/blob/main/docs/agent-budget.md#when-only-some-checks-are-shared). One extra shared minute each night brings the same NBA schedule under 20,000 credits.

Adding player points to that NBA board? [See how many props pages fit](https://github.com/JacobiusMakes/parlay-api-mcp/blob/main/docs/agent-budget.md#how-many-player-props-pages-fit) before scheduling the alert.

## Install in Claude Desktop

Open the [latest desktop release](https://github.com/JacobiusMakes/parlay-api-mcp/releases/latest)
and download its asset ending in `-directory.mcpb`. The release notes identify
the bundle version and validation performed. Open the downloaded file
(double-click, or drag it onto Claude Desktop). Claude
Desktop unpacks the bundle and runs the server with its managed uv
runtime, so no terminal or Python setup is needed.

Choose the 0.3.8 bundle to use the same server version as the pinned Python
install below. This version forwards an available account key on a requested
checkout. A keyless response can acknowledge an email request. Check your
inbox for delivery.

Leave the optional key field blank to try the board check. When you need account-backed data, set your key under Settings, Extensions, ParlayAPI.

The bundle source lives in [`mcpb/`](mcpb/). Rebuild it with
`npx @anthropic-ai/mcpb pack mcpb/`.

## Install (manual, any MCP client)

The local server needs Python 3.10 or later. The `uvx` command comes with [uv](https://docs.astral.sh/uv/getting-started/installation/), which fetches the package for you:

```bash
# Start the stdio server (normally launched by your MCP client):
uvx --from parlayapi-mcp==0.3.8 parlayapi-mcp
```

Without uv, install it in a virtual environment. Homebrew and most Linux Python installs refuse a system-wide `pip install`.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install parlayapi-mcp==0.3.8
```

Then set your client's `command` to the full path of `.venv/bin/parlayapi-mcp`, with no `args`. On Windows the file is `.venv\Scripts\parlayapi-mcp.exe`.

## Configure your MCP client

Zed, goose, OpenCode, Kilo Code or Devin Desktop: [set up the hosted connection](https://github.com/JacobiusMakes/parlay-api-mcp/blob/main/docs/editor-setup.md). Cline: [install steps](https://github.com/JacobiusMakes/parlay-api-mcp/blob/main/llms-install.md).

### Codex CLI

[Check the NBA board in one Codex session](docs/first-board-check.md#check-the-nba-board-in-codex-cli). Connect over HTTPS with just the public sports-board tool enabled for ParlayAPI. The guide includes the command, a first request and a dated result.

### Gemini CLI

Want to know how many NBA events the public board lists before you build an integration?
From a terminal with Gemini CLI installed, run:

```sh
gemini extensions install https://github.com/JacobiusMakes/parlayapi-gemini-extension
```

Start a new Gemini CLI session and enter `/parlay:board`. The command asks for one
keyless board lookup over HTTPS. A matching NBA row can report zero events. An
absent row leaves the count unknown. You can inspect individual events and
available prices in the [public odds preview](https://parlay-api.com/try?utm_source=github&utm_medium=repository&utm_campaign=mcp_setup&utm_content=gemini_board).

The [Gemini CLI extension](https://github.com/JacobiusMakes/parlayapi-gemini-extension) enables only `parlayapi_live_sports`. To remove it, run
`gemini extensions uninstall parlay-board`.

### VS Code and GitHub Copilot CLI

[Connect the public sports board in Copilot](docs/copilot-board.md). The setup enables one tool over HTTPS. It works without a ParlayAPI key or a local Python process.

### Claude Desktop and Cursor

In Cursor, [open the hosted ParlayAPI connection](https://cursor.com/install-mcp?name=parlayapi&config=eyJ1cmwiOiJodHRwczovL3BhcmxheS1hcGkuY29tL21jcC9odHRwIn0%3D). Review the server URL in Cursor and leave authentication empty for the public board. Ask it to call `parlayapi_live_sports` once and report the event count for `basketball_nba`. The [Cursor setup guide](docs/cursor-publishing.md#connect-to-the-hosted-board) includes the manual HTTPS configuration.

For local stdio, use the [keyless config file](claude_desktop_config.example.json) or add the server entry below to your existing configuration. Claude Desktop uses `~/Library/Application Support/Claude/claude_desktop_config.json` on macOS and `%APPDATA%\Claude\claude_desktop_config.json` on Windows. In Cursor, edit `.cursor/mcp.json`. The [packaged Cursor plugin](docs/cursor-publishing.md) has its own release and setup instructions.

```json
{
  "mcpServers": {
    "parlayapi": {
      "command": "uvx",
      "args": ["--from", "parlayapi-mcp==0.3.8", "parlayapi-mcp"]
    }
  }
}
```

Reload your client. Ask it to call `parlayapi_live_sports` once, match the exact `basketball_nba` key and report its `event_count`. A row with zero events and a missing sport are different outcomes. [Run the same check from Python](docs/first-board-check.md).

For an account-backed request, pass your own `PARLAYAPI_KEY` through your client's private environment configuration. Keep credentials out of prompts and shared project files.

### OpenClaw

Register the same local server with the keyless command.

```bash
openclaw mcp set parlayapi '{"command":"uvx","args":["--from","parlayapi-mcp==0.3.8","parlayapi-mcp"]}'
```

## Run locally with Docker

Build the stdio container from this repository:

```bash
docker build -t parlayapi-mcp:local .
docker run --rm -i --read-only --cap-drop=ALL --security-opt=no-new-privileges parlayapi-mcp:local
```

The process waits for MCP messages on stdin. It does not open a web server or
make an API call just by starting. Connect it through an MCP client; do not use
`-t`, which would allocate a terminal instead of the MCP stdio transport.

For account tools, configure your own `PARLAYAPI_KEY` in your MCP client's
secret configuration and pass that environment variable into the container:

```bash
docker run --rm -i --read-only --cap-drop=ALL --security-opt=no-new-privileges -e PARLAYAPI_KEY parlayapi-mcp:local
```

No key is baked into the image. Each user should configure their own key and
keep account responses within their own client. This container is not a shared
community feed. The MIT software license grants no data distribution rights;
[applicable Terms](https://parlay-api.com/terms) and any written agreement govern
API data use. These container defaults do not amend existing agreements.

Public discovery tools need no key. Account tools use your allowance; check
[current plans and limits](https://parlay-api.com/pricing). The existing tool set
also includes account creation, checkout-link creation, login-link email and
saved-book preferences. Approve those actions explicitly in your MCP client.
Listing tools itself creates no account, sends no email and starts no checkout.

For private security reports, email support@parlay-api.com. Do not put API keys
or account responses in public issues.

## Tools exposed

| Tool | Auth | Purpose |
|---|---|---|
| `parlayapi_signup` | none | Begin account signup with the user’s authorization and follow the response |
| `parlayapi_checkout_link` | none | Specify the chosen paid tier for checkout or the email handoff. Omitting it defaults to Pro |
| `parlayapi_magic_link` | none | Email a passwordless login link |
| `parlayapi_get_pricing` | none | Current public pricing and credit tiers |
| `parlayapi_live_sports` | none | Sport keys and event counts on the public board |
| `parlayapi_live_search` | none | Search live teams, players, and sport keys |
| `parlayapi_live_command_center` | none | Public best-line preview from `/live` |
| `parlayapi_source_quality` | none | Public source freshness and quality metadata |
| `parlayapi_book_coverage` | none | Public per-book five-gate coverage proof |
| `parlayapi_list_sports` | key | All available sport keys |
| `parlayapi_get_odds` | key | Game-level odds (h2h, spreads, totals) for a sport |
| `parlayapi_get_props` | key | Player prop odds for a sport |
| `parlayapi_best_line` | key | Best price per outcome across bookmakers. [Check the winning moneyline timestamp](docs/first-board-check.md#how-old-is-the-best-moneyline). This checkout separates alternate totals and spreads in `other_points`. |
| `parlayapi_verdict` | key | One-call "should I bet this?": fair price vs market, best book you can bet at, plain-English BET/PASS call |
| `parlayapi_set_bettable_books` | key | Remember the user's region/books so verdicts skip books they can't use |
| `parlayapi_parlay_verdict` | key | Grade a multi-leg parlay: combined fair price, best book to place it, EV, weakest leg, correlation warnings, payout |
| `parlayapi_best_bets` | key | Ranked +EV plays for a sport, scoped to books you can bet at, plus edge alerts |
| `parlayapi_account_info` | key | Tier, credits remaining, billing period |
| `parlayapi_find_arbitrage` | key | Cross-book arbitrage candidates, 3-way (home/draw/away) markets included |
| `parlayapi_find_ev` | key | Positive-EV bets vs a sharp book's no-vig fair line |
| `parlayapi_consensus` | key | Consensus (average) odds across all bookmakers per market |
| `parlayapi_find_middles` | key | Cross-book middle opportunities |

## Resources

`parlayapi://docs/quickstart` - Python and JS code samples.

## Local development

```bash
git clone https://github.com/JacobiusMakes/parlay-api-mcp
cd parlay-api-mcp
python3 -m venv .venv && . .venv/bin/activate   # Python 3.10 or later
pip install -e .

# Run against the local API instead of production:
PARLAYAPI_BASE_URL=http://127.0.0.1:8080 \
PARLAYAPI_KEY=your_local_test_key \
parlayapi-mcp
```

## Privacy Policy

This extension connects to ParlayAPI. See the [ParlayAPI Privacy Policy](https://parlay-api.com/privacy).

## License

MIT

---

Part of the [ParlayAPI](https://parlay-api.com) ecosystem: a sports odds API with a free tier of 1,000 credits per month, no card required. Explore all the tools at [github.com/JacobiusMakes](https://github.com/JacobiusMakes).
