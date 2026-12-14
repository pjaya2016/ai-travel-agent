from fastmcp import FastMCP

from flights.server import mcp as flights_mcp
from hotels.server import mcp as hotels_mcp

mcp = FastMCP(
    name="Travel",
    instructions=(
        "Search real-time flight offers and hotel rates. Flight prices expire: always show "
        "the expiry and tell the user the refund and change rules before they choose. "
        "Hotel prices change quickly: re-check before booking and always tell the user "
        "whether a room is refundable and its cancellation rules."
    ),
)
mcp.mount(flights_mcp)
mcp.mount(hotels_mcp)


if __name__ == "__main__":
    import os
    mcp.run(transport="http", host="0.0.0.0", port=int(os.environ.get("PORT", 8001)))
