# ai-travel-agent
Conversational agent that helps users plan trips by searching flights, hotels, and activities, building itineraries under budget constraints, and booking reservations.

## Travel MCP server

Configure `DUFFEL_ACCESS_TOKEN` and `LITEAPI_KEY` in `.env` using sandbox
credentials, and set `AUTH0_DOMAIN`, `MCP_AUDIENCE`, and `RESOURCE_URL` as
shown in `.env.example`. All five settings are required by the combined server
at startup. Environment variables take precedence over `.env`; `RESOURCE_URL`
must be the HTTPS URL for the `/mcp` endpoint.

From the project root, run:

```shell
python -m server
```

Connect your MCP client to `http://127.0.0.1:8001/mcp`. The server exposes
`search_flights` and `search_hotels`. Open `http://127.0.0.1:8001/` in a
browser for an overview of the server.
The overview includes an interactive architecture and request-flow diagram.
Its 3D view loads Three.js from jsDelivr; a text walkthrough remains available
if the library or WebGL cannot load, or if JavaScript is disabled.

The combined server requires an Auth0 access token for every HTTP request to
`/mcp`, including local requests. Send it as `Authorization: Bearer <token>`.
Tokens must use RS256, include an expiration, have issuer
`https://<AUTH0_DOMAIN>/`, and match `MCP_AUDIENCE`. Obtain the token from
Auth0 using an authorized client; the server validates it against Auth0's JWKS.

OAuth protected resource metadata is public at
`/.well-known/oauth-protected-resource` and
`/.well-known/oauth-protected-resource/mcp`. It identifies the configured
`RESOURCE_URL`, even when the server is running locally. The overview and
OPTIONS requests do not require a token.
Use `python -m server` to start the protected HTTP server. Code that constructs
an HTTP app directly with `mcp.http_app()` must import `HTTP_MIDDLEWARE` from
`security.auth0` and pass
`middleware=HTTP_MIDDLEWARE`; otherwise that app is not protected.

The combined server also exposes the `plan_trip` MCP prompt. Select it in an
MCP client and optionally provide `trip_request` (for example, "Hotels in
Tokyo"). It guides the agent to ask for missing details and search flights,
hotels, or both as requested. Results use test/sandbox credentials; the server
does not make bookings. Prompt definitions are kept in `prompts.py`.

The provider clients share HTTP request handling in `shared_http.py`. Reusable
MCP input types are defined in `models/inputs.py`.

The standalone servers remain available with `python -m flights.server` on
port 8001 and `python -m hotels.server` on port 8002. The combined server and
standalone flight server cannot run at the same time because they use the same
port. The standalone servers do not use the combined server's authentication.
