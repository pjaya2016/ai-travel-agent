# ai-travel-agent
Conversational agent that helps users plan trips by searching flights, hotels, and activities, building itineraries under budget constraints, and booking reservations.

## Travel MCP server

Configure both `DUFFEL_ACCESS_TOKEN` and `LITEAPI_KEY` in `.env` using sandbox
credentials as shown in `.env.example`. The combined server requires both keys
at startup.

From the project root, run:

```shell
python -m server
```

Connect your MCP client to `http://127.0.0.1:8001/mcp`. The server exposes
`search_flights` and `search_hotels`.

The provider clients share HTTP request handling in `shared_http.py`. Reusable
MCP input types are defined in `models/inputs.py`.

The standalone servers remain available with `python -m flights.server` on
port 8001 and `python -m hotels.server` on port 8002. The combined server and
standalone flight server cannot run at the same time because they use the same
port.
