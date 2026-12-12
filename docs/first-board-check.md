# Check one sport on the public board

Does the board currently list the sport your project needs? The public MCP tool returns sport keys and event counts. This check uses the installed server, makes one public data request and works without an account, API key or language model.

To check another league, [find its sport key](https://jacobiusmakes.github.io/parlayapi-notebooks/league-key-finder/), select **Load public board** and search by name. Copy the key and replace `basketball_nba` in the example below. The two requests can return different counts if the board changes.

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

On December 4, 2026 at 15:55 UTC, one call through the Codex client returned `basketball_nba` with `event_count: 25`. That was the board count at the time of the check. To inspect one game's bookmaker, market and price, [open the public odds preview](https://parlay-api.com/try). To evaluate account-backed data for your own project, [create a ParlayAPI account](https://parlay-api.com/signup?utm_source=github&utm_medium=codex_guide&utm_campaign=mcp_setup&utm_content=codex_board).

## Try it in your MCP client

With ParlayAPI connected, paste this request and substitute the sport key you need.

> Check whether the public board lists `basketball_nba`. Call only `parlayapi_live_sports`, once. Match the exact sport key and report the returned event count, with the tool name as its source. If the row or count is missing, say which is missing. If the call fails, report the error and stop. Leave account tools unused.

## Interpret the answer

Suppose a fictional board returns `{"key":"basketball_nba","event_count":3}`. That supports the sentence “The board listed three NBA events when checked.” It gives you no bookmaker, period, market, price or quote timestamp. A request to show *a current NBA price* still needs the event, bookmaker, market, period and outcome before choosing an odds lookup. If the selected outcome has a null price, leave the price unknown.

For a project that already has a specific odds row, the [evaluation lab](https://parlay-api.com/tools/evaluation-lab) lets you check the fields that matter to your application.
