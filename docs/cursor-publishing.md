# ParlayAPI for Cursor

## Connect to the hosted board

[Add the hosted server to Cursor](https://cursor.com/install-mcp?name=parlayapi&config=eyJ1cmwiOiJodHRwczovL3BhcmxheS1hcGkuY29tL21jcC9odHRwIn0%3D). The link supplies the name `parlayapi` and the URL `https://parlay-api.com/mcp/http`. Review the connection in Cursor. For the public board, leave the credential field empty.

If you prefer to configure it yourself, add this entry inside the `mcpServers` object in your Cursor MCP settings.

```json
{
  "parlayapi": {
    "url": "https://parlay-api.com/mcp/http"
  }
}
```

Try this prompt in Cursor.

> Call `parlayapi_live_sports` once. Find the exact `basketball_nba` row and report its event count. If the board omits that sport or its count, tell me which is missing.

A reported count of zero is a valid observation. To inspect individual games and prices, [open the public odds preview](https://parlay-api.com/try).

When your project needs account-backed odds, [create a ParlayAPI account](https://parlay-api.com/signup?utm_source=github&utm_medium=editor_setup&utm_campaign=mcp_setup&utm_content=cursor_hosted_board). Keep your key in private client settings.

## Install the local plugin

This repository includes a Cursor plugin manifest in `.cursor-plugin/plugin.json`.
It loads `cursor-mcp.json` and the `parlayapi-mcp` 0.3.6 package.
Install [uv](https://docs.astral.sh/uv/getting-started/installation/) on the machine
that runs the MCP server. The existing `.plugin/` metadata serves a separate
community format; use this repository's Cursor manifest for the official portal.

### Configuration

The plugin declares an optional `PARLAYAPI_KEY` variable, defaulting to empty.
Public discovery is available with that default. For authenticated access,
configure your own ParlayAPI key through Cursor's plugin variable settings.
Team administrators manage these values under Dashboard > Plugins > Configure.
Do not commit the key or put it in an install URL. Each account's allowance
applies to its requests; inspect current pricing through `parlayapi_get_pricing`.

First inspect the tool list. A later request can inspect source coverage with
`parlayapi_book_coverage` before choosing a sport or market. Account creation,
login email, checkout-link creation and preference changes are separate actions;
approve them only when you want them. No tools are automatically approved by
this package. Software installation does not grant API data redistribution rights.

For a client without plugin variables, use the manual Cursor configuration in
the main README and place your own key only in your private local configuration.

## Publisher handoff

Submit `https://github.com/JacobiusMakes/parlay-api-mcp` through the
[official Cursor publishing portal](https://cursor.com/marketplace/publish).
The manifest, icon, MCP configuration, README and
[privacy policy](https://parlay-api.com/privacy) are public.

This is a prepared package, not an approved Cursor marketplace listing.
Schema and protocol checks do not certify a native Cursor installation; complete
that client verification before claiming it in a submission.

Reference: [Cursor plugin manifest, variables and submission requirements](https://prod.cursor.com/docs/reference/plugins).
