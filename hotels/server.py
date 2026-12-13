from datetime import date
from typing import Annotated

import httpx
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from pydantic import Field

from hotels.liteapi_client import LiteAPIError, pick_cheapest, search_rates

mcp = FastMCP(
    name="Hotels",
    instructions=(
        "Search real-time hotel rates. Prices change quickly: re-check before booking. "
        "Always tell the user whether a room is refundable and its cancellation rules."
    ),
)

Date = Annotated[str, Field(pattern=r"^\d{4}-\d{2}-\d{2}$", description="Date as YYYY-MM-DD")]
CountryCode = Annotated[str, Field(pattern=r"^[A-Z]{2}$", description="2-letter ISO country code, e.g. JP")]
Currency = Annotated[str, Field(pattern=r"^[A-Z]{3}$", description="3-letter currency code, e.g. USD")]

MAX_NIGHTS = 30


def _check_dates(checkin: str, checkout: str) -> None:
    """Rules that need BOTH dates, or today's date, so a pattern can't check them."""
    try:
        start = date.fromisoformat(checkin)
        end = date.fromisoformat(checkout)
    except ValueError:
        raise ToolError("Invalid date. Use real calendar dates in YYYY-MM-DD format.")

    if start < date.today():
        raise ToolError("Check-in date is in the past.")
    if end <= start:
        raise ToolError("Check-out must be after check-in.")
    if (end - start).days > MAX_NIGHTS:
        raise ToolError(f"Stays longer than {MAX_NIGHTS} nights are not supported.")


@mcp.tool
async def search_hotels(
    city: Annotated[str, Field(min_length=2, max_length=60, description="City name in English, e.g. Tokyo")],
    country_code: CountryCode,
    checkin: Date,
    checkout: Date,
    adults: Annotated[int, Field(ge=1, le=8)] = 2,
    currency: Currency = "USD",
    refundable_only: bool = False,
    max_results: Annotated[int, Field(ge=1, le=10)] = 5,
) -> list[dict]:
    """Search hotels in a city and return the cheapest options first.

    Each hotel shows its cheapest room. Fields:
    - offer_id: needed to book later
    - total_price: for the whole stay; price_per_night is also given
    - refundable: true/false, or null if unknown (tell the user, never guess)
    - cancel_rules: deadlines and fees for cancelling
    Prices change quickly, so always re-check before booking.
    """
    _check_dates(checkin, checkout)

    try:
        result = await search_rates(
            city, country_code, checkin, checkout,
            adults=adults, currency=currency, refundable_only=refundable_only,
        )
    except httpx.HTTPStatusError as e:
        raise ToolError(f"Hotel search failed ({e.response.status_code}). Check the city, country and dates.")
    except httpx.TimeoutException:
        raise ToolError("The hotel search took too long. Try again.")
    except LiteAPIError as e:
        raise ToolError(f"Hotel search failed: {e}")

    hotels = pick_cheapest(result, checkin, checkout, max_results)
    if not hotels:
        raise ToolError("No rooms available for those dates. Try other dates or a nearby city.")
    return hotels


if __name__ == "__main__":
    mcp.run(transport="http", port=8002)