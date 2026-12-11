# Which clock are you reading?

Suppose an NBA feed shows a sportsbook poll two seconds ago. Can you put “updated two seconds ago” beside the Celtics moneyline? A poll records source activity. To date the moneyline, you need the timestamp for that event, bookmaker and selection.

[Open the source report reader](https://jacobiusmakes.github.io/parlayapi-notebooks/source-quality-reader/). Its fictional Harbor example pairs a two-second poll with an 81-second archive write. The reader also opens the JSON file produced below.

## Capture a public report

Use Node.js 24.22.1 or later in the 24.x series and npm. From a terminal, run the official MCP Inspector against ParlayAPI’s hosted endpoint. This command calls one public tool and writes its reply to `quality.json` in the current directory. It needs no account or API key.

```sh
npm exec --yes --package=@modelcontextprotocol/inspector@2.17.0 -- \
  mcp-inspector --cli https://parlay-api.com/mcp/http --transport http \
  --method tools/call --tool-name parlayapi_source_quality \
  --tool-arg minutes=10 --tool-arg limit=8 > quality.json
```

Open the report reader and select that file. It processes the file in your browser. The snapshot time comes from `generated_at_ms`. A saved report keeps that time when you reopen it.

| Field | How to use it |
| --- | --- |
| `freshness_signal` and `age_s` | Read them together. The signal identifies which observation supplied the reported age, such as a poll pulse, latest-state observation or archive write. |
| `price_write_age_s` | Age of the latest priced archive write reported for that source. A numeric zero is a measured value. A null value leaves the age unknown. |
| `archive_fetch_status` | Check whether the archive lookup completed, degraded or was skipped. Missing write ages during a degraded lookup leave archive activity unresolved. |
| `source_count_returned` and `source_count_total` | The requested limit controls how many source rows you see. A source missing from this slice may appear elsewhere in the report. |

In a December 4, 2026 run at 19:29:41 UTC, Inspector returned eight of 46 source rows. All eight displayed rows used a poll pulse and had a null archive write age. The archive lookup reported `degraded`. That snapshot documented eight poll observations. It supplied no archive write age for those eight rows and no timestamp for an individual Celtics price.

## Check an archive-write age limit

Harbor’s last poll was two seconds old in each of two fictional reports. Its last priced archive write was 18 seconds old in the first report and 88 seconds old in the second. If your research job accepts writes up to 60 seconds old, only the first observation qualifies.

Save [archive_write_check.py](https://raw.githubusercontent.com/JacobiusMakes/parlay-api-mcp/main/examples/archive_write_check.py) in your working directory and run it with Python 3.10 or later. It uses the standard library and reads local files. Try the fictional case first.

```sh
python3 archive_write_check.py --demo
```

The result is `crossed_above`. Try `--demo --limit-seconds 88` and the result becomes `stayed_within`. An age equal to your limit qualifies.

For your own check, save two Inspector captures from the same endpoint with the same reporting and archive windows. Give the files distinct names and pass the earlier report first. Replace `harbor` with an exact `source` value from your files.

```sh
python3 archive_write_check.py earlier.json later.json --source harbor --limit-seconds 60
```

Read `decision` in the JSON output. A source absent from either returned slice, an unconfirmed archive lookup, or a missing or negative write age yields `unknown`. The evidence fields explain which observation was missing. A malformed report or reversed capture order stops the check. The output labels the fictional demo and saved-file runs separately. It includes both report times in Unix milliseconds, the threshold, ages and decision. You can share the small result inside your team while keeping the original reports private.

For an internal alert, route `crossed_above` to review only after the recipient opts in. Treat `unknown` as a request to check the evidence. Two samples identify the observed transition. Determining when a particular game’s price changed requires matched selection-level observations.

## Check a particular selection

[Open the public odds preview](https://parlay-api.com/try?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_source_quality). Record the game, scheduled start, bookmaker, market, outcome, price and any timestamp the response supplies. Keep the time your client received the response separately. Use two matched observations if your question is whether a price changed.

[ToolSDK registry entry](https://toolsdk-ai.github.io/toolsdk-mcp-registry/#parlayapi-mcp) · [MCP Inspector CLI documentation](https://github.com/modelcontextprotocol/inspector/tree/main/clients/cli)
