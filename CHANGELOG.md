# Changelog

## Unreleased

- The Python checkout tool stops before making a request if the specified tier is blank or unknown. Omitting the argument still defaults to Pro for compatibility. Pass the chosen tier explicitly.
- A refused call now says why: the API's error code, message and next step (for example out of credits with the reset date, unknown sport key, rejected key or rate limit). Before, MCP SDK 2.x showed only "Error executing tool ...". The hosted server at parlay-api.com/mcp/http already did this.
- `parlayapi_signup` for an email that already has an account answers `account_exists` instead of failing.
- `parlayapi_book_coverage` returns the summary, book totals and up to 25 rows (failing and warning first), with `sport_key`, `bookmaker` and `limit` filters. The full table was about 580,000 characters on December 24, 2026.
- An empty odds, props or best-line answer says what that can mean, such as a sport out of season.
- The Cursor plugin configuration pins 0.3.8.

## 0.3.8

- Forward an available configured or per-request API key when requesting a checkout link. Account ownership remains validated by the backend; keyless requests retain the existing email flow.
- Clarify that an email-flow acknowledgement does not prove email delivery. Other keyless tools continue to omit the configured key.
- Add offline checkout regression tests and align the Python package and registry metadata with 0.3.8.

This change preserves the standalone server's other tools and qualified arbitrage descriptions. The separately pinned 0.3.6 desktop bundle is not rebuilt and does not include this checkout fix.

## 0.3.7

- Point the packaged README to the latest desktop release and its `-directory.mcpb` asset, so later desktop releases do not leave PyPI readers on a fixed older download.
- Remove the outdated bundle-pending notice from the published package description by including the current README.
- Update Python package and required registry metadata to 0.3.7. Server implementation and dependencies are unchanged from 0.3.6.

The desktop bundle is released separately. The available 0.3.6 directory bundle contains the same server implementation and corrected tool descriptions. This Python documentation release does not rebuild it or change existing client/catalog pins.

## 0.3.6

- Ship the existing checkout-tool description fix: look up current plans with `parlayapi_get_pricing` instead of quoting fixed prices.
- Ship the existing arbitrage-tool description fix: calculations depend on returned quotes and filters, profit is not guaranteed, and availability depends on the requested event, market, and source.
- Include the current public-repository README in the Python package and align registry, Cursor, and LobeHub metadata with 0.3.6.

The server implementation is unchanged from the corrected main branch. No API requests, account actions, or billing behavior are added. The separately locked MCPB remains on 0.3.5 until its dependency lock and bundle can be rebuilt after Python package publication.
