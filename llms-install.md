# Install ParlayAPI in Cline

ParlayAPI is a hosted MCP server for sports odds and player props. It needs no local install, no Python and no key for the public tools.

## Steps

1. Open `cline_mcp_settings.json` (in Cline: MCP Servers, then Configure).
2. Add this entry inside `mcpServers`. Keep the other entries as they are.

```json
{
  "mcpServers": {
    "parlayapi": {
      "type": "streamableHttp",
      "url": "https://parlay-api.com/mcp/http",
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

The `type` line matters. Without it Cline uses the old `sse` transport and the connection fails.

3. Check the connection by calling `parlayapi_live_sports` once. It takes no key.

## Full odds, account info and saved books

For full odds, account info and saved books, the user can [create a free account](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_setup&utm_campaign=cline_board) or use their existing one. Free includes 1,000 credits a month with no card. The user replaces the key placeholder privately in their own settings. Do not ask for the key in the chat and do not write it into project files.

```json
{
  "mcpServers": {
    "parlayapi": {
      "type": "streamableHttp",
      "url": "https://parlay-api.com/mcp/http",
      "headers": { "Authorization": "Bearer <your ParlayAPI key>" },
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

## Rules for the assistant

Leave `autoApprove` empty. Ask for separate permission before creating an account, sending a login email, requesting a checkout link or saving book preferences.

For a plan comparison, call only `parlayapi_get_pricing`. Never treat a question about cost as permission to request checkout. An existing subscriber can [open billing](https://parlay-api.com/upgrade) directly.

If the user explicitly requests a link, confirm the account and paid plan first. Pass the exact `tier` to `parlayapi_checkout_link`. Omitting it can select Pro. For Starter use `"tier": "starter"`.

- `mode: email_sent` acknowledges a request. It provides no checkout URL and confirms neither account existence nor delivery. Ask the user to check their inbox privately. Never request a forwarded sign-in link or retry automatically.
- `mode: authenticated` with a `checkout_url` can open billing for a verified owner. Keep the URL private. Ask the user to verify the plan, interval and amount before paying.

Neither result proves payment. For an error or unexpected response, stop and let the user check billing.
