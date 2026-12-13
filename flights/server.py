from typing import Annotated, Literal

import httpx
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from pydantic import Field

from flights.duffel_client import search_offers, summarize_offer

mcp = FastMCP(
    name="Flights",
    instructions=(
        "Search real-time flight offers. Prices expire: always show the expiry. "
        "Always tell the user the refund and change rules before they choose."
    ),
)

# Reusable input types: a rule + a description the AI reads
Airport = Annotated[str, Field(pattern=r"^[A-Z]{3}$", description="3-letter IATA airport code, e.g. LHR")]
Date = Annotated[str, Field(pattern=r"^\d{4}-\d{2}-\d{2}$", description="Date as YYYY-MM-DD")]


@mcp.tool
async def search_flights(
    origin: Airport,
    destination: Airport,
    departure_date: Date,
    return_date: Date | None = None,
    adults: Annotated[int, Field(ge=1, le=9)] = 1,
    cabin_class: Literal["economy", "premium_economy", "business", "first"] = "economy",
    max_results: Annotated[int, Field(ge=1, le=10)] = 5,
) -> list[dict]:
    """Search flights between two airports and return the cheapest offers first.

    Leave return_date empty for a one-way trip. Each offer has:
    - offer_id: needed to book later
    - expires_at: the price is only valid until then
    - legs: one per direction, with times, stops and flight numbers
    - refund / change: whether allowed and the penalty. allowed=null means
      the airline did not say; tell the user it is unknown, never guess.
    """
    try:
        offers = await search_offers(origin, destination, departure_date, return_date, adults, cabin_class)
    except httpx.HTTPStatusError as e:
        raise ToolError(f"Flight search failed ({e.response.status_code}). Check the airports and dates.")
    except httpx.TimeoutException:
        raise ToolError("Airlines took too long to answer. Try again.")

    if not offers:
        raise ToolError("No flights found. Try other dates or nearby airports.")

    cheapest = sorted(offers, key=lambda o: float(o["total_amount"]))[:max_results]
    return [summarize_offer(o) for o in cheapest]


if __name__ == "__main__":
    mcp.run(transport="http", port=8001)