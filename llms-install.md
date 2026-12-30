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

Signup, the login email and the checkout link work without a key. For full odds, account info and saved books, use the user's own ParlayAPI key (free plan: 1,000 credits a month, no card, at https://parlay-api.com/signup). The user adds it to the entry themselves. Do not ask for the key in the chat and do not write it into project files.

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

Leave `autoApprove` empty. The server has tools that create an account, send a login email, make a checkout link and save book preferences. Call them only when the user asks for that action.
