# Add ParlayAPI to Zed, goose, OpenCode, Kilo Code and Devin Desktop

One hosted address for all of them: `https://parlay-api.com/mcp/http` (Streamable HTTP). The public tools work without a key. Full odds, account info and saved books need your own ParlayAPI key, sent as `Authorization: Bearer <your ParlayAPI key>`. Keep a key only in your private user settings, never in a project file.

**Comparing plans?** Ask your assistant to call only `parlayapi_get_pricing`. For a worked example, [check when one more NBA game night changes the plan](choose-a-plan.md). You can also [open billing for an existing account](https://parlay-api.com/upgrade).

Approve signup, login email and checkout requests separately. When requesting a link, specify the paid tier you chose. Omitting it can select Pro. A matching account key can return `mode: authenticated` with a private `checkout_url`. Without a matching key, `mode: email_sent` only acknowledges a request. Check your inbox privately or use billing above. Don't paste login links into chat or have the assistant retry. Check your plan, interval and price before paying. Neither response confirms payment.

Cline has its own page: [llms-install.md](../llms-install.md).

First prompt to try: `Call parlayapi_live_sports once and tell me which sports are on the board.`

## Zed

Settings, AI, MCP Servers, Add Server, Add Remote Server, or add to your settings file:

```json
{
  "context_servers": {
    "parlayapi": {
      "url": "https://parlay-api.com/mcp/http"
    }
  }
}
```

Zed's documentation says it may ask you to sign in when a remote server has no `Authorization` header. ParlayAPI has no OAuth sign-in. To use your key, add `"headers": { "Authorization": "Bearer <your ParlayAPI key>" }`.

## goose

goose Desktop can add it from the address below. GitHub does not make `goose://` addresses clickable, so copy it and paste it into your browser's address bar:

```text
goose://extension?url=https%3A%2F%2Fparlay-api.com%2Fmcp%2Fhttp&type=streamable_http&timeout=300&id=parlayapi&name=ParlayAPI&description=Sports%20odds%20and%20player%20props
```

Or add to `~/.config/goose/config.yaml`:

```yaml
extensions:
  parlayapi:
    type: streamable_http
    name: ParlayAPI
    enabled: true
    uri: "https://parlay-api.com/mcp/http"
    timeout: 300
```

With a key, add `headers: { Authorization: "Bearer <your ParlayAPI key>" }` under `parlayapi`, indented like `uri`.

## OpenCode

`opencode.jsonc` (the `mcp.servers` form of OpenCode 2):

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "parlayapi": {
        "type": "remote",
        "url": "https://parlay-api.com/mcp/http",
        "oauth": false
      }
    }
  }
}
```

With a key, add `"headers": { "Authorization": "Bearer {env:PARLAY_API_KEY}" }` and set `PARLAY_API_KEY` in your environment.

## Kilo Code

`kilo.jsonc`:

```json
{
  "mcp": {
    "parlayapi": {
      "type": "remote",
      "url": "https://parlay-api.com/mcp/http",
      "enabled": true
    }
  }
}
```

With a key, add `"headers": { "Authorization": "Bearer <your ParlayAPI key>" }` inside the `parlayapi` entry, in your global config under `~/.config/kilo`, not in a project file.

## Devin Desktop (formerly Windsurf)

User file `~/.config/devin/mcp_config.json`:

```json
{
  "mcpServers": {
    "parlayapi": {
      "url": "https://parlay-api.com/mcp/http",
      "transport": "http"
    }
  }
}
```

With a key, add `"headers": { "Authorization": "Bearer <your ParlayAPI key>" }` inside the `parlayapi` entry of this user file.
