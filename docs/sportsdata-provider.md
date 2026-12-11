# Use ParlayAPI inside sportsdata-mcp

Does the NBA preview return a priced matchup right now? How much history does a particular source have? You can ask both questions from the independent [sportsdata-mcp](https://github.com/DanielTomaro13/sportsdata-mcp) client ecosystem. The ParlayAPI tools are available in this pinned preview of our public fork. The published upstream 0.33.0 package does not include them.

## Install the preview

On macOS or Linux, start in a project directory with Python 3.11 or newer and Git installed. This creates an isolated environment for the trial.

```sh
python3 -m venv .sportsdata-trial
.sportsdata-trial/bin/python -m pip install "sportsdata-mcp @ git+https://github.com/JacobiusMakes/sportsdata-mcp.git@d5ff5da370bc152ca471725e71c23116509b84a8"
SPORTSDATA_MCP_GROUPS=parlayapi.public .sportsdata-trial/bin/sportsdata-mcp doctor
```

The doctor command makes a public preview request. It reports whether it reached the endpoint. To use both tools, point your local MCP client at the absolute path of `.sportsdata-trial/bin/sportsdata-mcp`, set its argument to `serve`, and set `SPORTSDATA_MCP_GROUPS` to `parlayapi.public`. Neither tool needs a key.

## Try these questions

1. **What price did one book return?** Ask the client to call `parlayapi_nba_preview` once and show one game, book, team, moneyline price and the available market timestamp. The preview can return up to five events. If none contain a matching quote, keep that outcome in the answer.
2. **Does this archive cover my project?** Ask for `parlayapi_archive_coverage` with sport `basketball_nba` and source `draftkings_an`. Read the returned filters, row count and earliest and latest game dates. Those dates can span gaps, and rows can contain results alone. A player prop needs a separately identified player, side, line and price.

[Inspect the six-file provider change](https://github.com/JacobiusMakes/sportsdata-mcp/commit/d5ff5da370bc152ca471725e71c23116509b84a8) · [Evaluate player prop coverage](https://parlay-api.com/player-props-api) · [Create a ParlayAPI account for your own project](https://parlay-api.com/signup?utm_source=github&utm_medium=provider_integration&utm_campaign=sportsdata_provider_trial&utm_content=install_guide).
