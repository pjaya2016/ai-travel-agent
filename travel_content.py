from starlette.requests import Request
from starlette.responses import HTMLResponse


async def overview(request: Request) -> HTMLResponse:
    return HTMLResponse("""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Travel MCP Server</title></head>
<body>
  <h1>Travel MCP Server</h1>
  <p>This server helps MCP clients search for flight offers and hotel rates.</p>
  <ul>
    <li><code>search_flights</code>: search flight offers by route and dates.</li>
    <li><code>search_hotels</code>: search hotel rates by city and dates.</li>
    <li><code>plan_trip</code>: a prompt for planning with either or both tools.</li>
  </ul>
  <p>Connect an MCP client to <code>/mcp</code>.</p>
  <p>Providers use test or sandbox credentials. The server does not book trips.
  Prices and availability can change; check the conditions before booking.</p>
</body>
</html>""")
