# Use ParlayAPI inside sportsdata-mcp

Which team does a sportsbook favor in an NBA matchup? How far back does the archive go for that source? [sportsdata-mcp now includes two ParlayAPI tools](https://github.com/DanielTomaro13/sportsdata-mcp/blob/72437d07a3e42908e29f07a642f5b5e2989a3d93/documentation/ParlayAPI.md) for answering those questions. Both work without a key or account.

## Install the preview

On macOS or Linux, start in a new folder with Git and Python 3.11 or later. These commands install the [upstream commit that added the tools](https://github.com/DanielTomaro13/sportsdata-mcp/pull/30) in a separate environment. The last command checks the local tool list without requesting odds.

```sh
python3 -m venv .sportsdata-trial
.sportsdata-trial/bin/python -m pip install "sportsdata-mcp @ git+https://github.com/DanielTomaro13/sportsdata-mcp.git@72437d07a3e42908e29f07a642f5b5e2989a3d93"
.sportsdata-trial/bin/sportsdata-mcp list-groups | grep '^parlayapi\.public '
```

Look for `parlayapi.public` with two tools. In your MCP client, set the command to the absolute path of `.sportsdata-trial/bin/sportsdata-mcp`, pass `serve` as the argument and set the environment variable `SPORTSDATA_MCP_GROUPS` to `parlayapi.public`. Reconnect the client.

## Try these questions

**Who is favored?** Paste this into your connected client.

> Call `parlayapi_nba_preview` once. Pick one game and one sportsbook with prices for both teams in the same `h2h` market. Show both team names, both American odds, the sportsbook and the market update time if available. Which team would pay back less on a winning $100? If the payouts are equal, say so.

The lower payout identifies the favorite at that sportsbook. Both totals include the original $100. A sample contains at most five games. A successful response can have no matching pair. If a request fails, leave the game count unknown.

**What history does one source have?** This is a separate example. Archive source names can differ from the names on the current board.

> Call `parlayapi_archive_coverage` with `sport_key=basketball_nba` and `source=draftkings`. Confirm both values in `filters_applied`. Report the row count and the earliest and latest game dates when available.

A zero count means the lookup reported no matching rows. For another source, choose an exact identifier from the [NBA archive source list](https://parlay-api.com/v1/historical/coverage?sport_key=basketball_nba). A date span can include gaps, future fixtures and results without prices. Check the market and date you need before building a historical model.

[Compare returns for both teams in a browser](https://jacobiusmakes.github.io/parlayapi-collections/two-books/) · [Evaluate player prop coverage](https://parlay-api.com/player-props-api) · [Create a ParlayAPI account for your own project](https://parlay-api.com/signup?utm_source=github&utm_medium=provider_integration&utm_campaign=sportsdata_provider_trial&utm_content=install_guide).
