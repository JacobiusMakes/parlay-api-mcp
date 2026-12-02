# Check the public sports board in Copilot

Use this check to decide whether the board currently lists your sport. It uses one hosted tool and needs no ParlayAPI account. You need a Copilot client with MCP enabled.

## Connect one tool

With GitHub Copilot CLI, add the server to your user configuration and inspect the saved entry.

```sh
copilot mcp add --transport http --tools parlayapi_live_sports parlay-board https://parlay-api.com/mcp/http
copilot mcp get parlay-board --json
```

In VS Code with the Copilot harness, use the same portable user configuration. Merge the `parlay-board` entry below into the `mcpServers` object in your user's `~/.copilot/mcp-config.json`, or in `$COPILOT_HOME/mcp-config.json` when set. If the file is new, use the complete example. A remote session reads the configuration on its execution host.

```json
{
  "mcpServers": {
    "parlay-board": {
      "type": "http",
      "url": "https://parlay-api.com/mcp/http",
      "tools": ["parlayapi_live_sports"]
    }
  }
}
```

Leave authentication empty for this check. [Microsoft’s portable MCP configuration reference](https://code.visualstudio.com/docs/agents/reference/mcp-configuration)

If you prefer an editor-managed connection, [review the hosted server in VS Code](https://vscode.dev/redirect?url=vscode%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522parlayapi%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fparlay-api.com%252Fmcp%252Fhttp%2522%257D). That link opens the full server configuration for review. Use the one-tool configuration above if you only need the board.

## Check the board

Start a Copilot session with the server enabled. Ask:

> Call parlayapi_live_sports once. Find the row whose key is exactly basketball_nba. Report its event_count. If the row is missing, say the sport was absent from this response. If the call fails, report the error and stop.

Open the tool result to verify the row. A count of zero on a matching row is a reported zero. A missing row, a request failure, or a response without a usable count leaves the event count unknown. A board count alone cannot tell you which games have a priced market. To inspect events and available prices, [open the public odds preview](https://parlay-api.com/try?utm_source=github&utm_medium=repository&utm_campaign=mcp_setup&utm_content=copilot_board).

When you finish, you can remove the CLI entry with `copilot mcp remove parlay-board`.
