import os
import unittest
from unittest.mock import AsyncMock, patch

from fastmcp import Client
from fastmcp.exceptions import ToolError

with patch.dict(
    os.environ,
    {"DUFFEL_ACCESS_TOKEN": "duffel_test_placeholder", "LITEAPI_KEY": "sand_placeholder"},
):
    from flights.server import mcp as flights_mcp
    from hotels.server import mcp as hotels_mcp
    from server import mcp


class CombinedServerTests(unittest.IsolatedAsyncioTestCase):
    async def test_discovers_original_tools_and_schemas(self):
        async with Client(mcp) as client:
            combined = {tool.name: tool.input_schema for tool in await client.list_tools()}

        original = {}
        for server in (flights_mcp, hotels_mcp):
            async with Client(server) as client:
                original.update({tool.name: tool.input_schema for tool in await client.list_tools()})

        self.assertEqual(set(combined), {"search_flights", "search_hotels"})
        self.assertEqual(combined, original)

        flights = combined["search_flights"]["properties"]
        hotels = combined["search_hotels"]["properties"]
        date_schema = {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$", "description": "Date as YYYY-MM-DD"}
        airport_schema = {"type": "string", "pattern": "^[A-Z]{3}$", "description": "3-letter IATA airport code, e.g. LHR"}
        self.assertEqual(flights["origin"], airport_schema)
        self.assertEqual(flights["destination"], airport_schema)
        self.assertEqual(flights["departure_date"], date_schema)
        self.assertEqual(flights["return_date"], {"anyOf": [date_schema, {"type": "null"}], "default": None})
        self.assertEqual(hotels["checkin"], date_schema)
        self.assertEqual(hotels["checkout"], date_schema)
        self.assertEqual(hotels["country_code"], {
            "type": "string", "pattern": "^[A-Z]{2}$", "description": "2-letter ISO country code, e.g. JP"
        })
        self.assertEqual(hotels["currency"], {
            "type": "string", "pattern": "^[A-Z]{3}$", "description": "3-letter currency code, e.g. USD",
            "default": "USD",
        })

    async def test_dispatches_both_tools(self):
        offers = [{"total_amount": "200"}, {"total_amount": "100"}]
        hotel = {"name": "Example Hotel"}
        flight_search = AsyncMock(return_value=offers)
        hotel_search = AsyncMock(return_value={"data": [], "hotels": []})
        with (
            patch("flights.server.search_offers", flight_search),
            patch("flights.server.summarize_offer", side_effect=lambda offer: offer),
            patch("hotels.server.search_rates", hotel_search),
            patch("hotels.server.pick_cheapest", return_value=[hotel]),
        ):
            async with Client(mcp) as client:
                flights = await client.call_tool(
                    "search_flights",
                    {"origin": "LHR", "destination": "JFK", "departure_date": "2099-01-01"},
                )
                hotels = await client.call_tool(
                    "search_hotels",
                    {"city": "Tokyo", "country_code": "JP", "checkin": "2099-01-01", "checkout": "2099-01-02"},
                )

        self.assertEqual(flights.data, list(reversed(offers)))
        self.assertEqual(hotels.data, [hotel])
        flight_search.assert_awaited_once_with("LHR", "JFK", "2099-01-01", None, 1, "economy")
        hotel_search.assert_awaited_once_with(
            "Tokyo", "JP", "2099-01-01", "2099-01-02",
            adults=2, currency="USD", refundable_only=False,
        )

    async def test_tool_errors_are_preserved(self):
        with (
            patch("flights.server.search_offers", new_callable=AsyncMock, return_value=[]),
            patch("hotels.server.search_rates", new_callable=AsyncMock, return_value={"data": [], "hotels": []}),
        ):
            async with Client(mcp) as client:
                with self.assertRaisesRegex(ToolError, "No flights found"):
                    await client.call_tool(
                        "search_flights",
                        {"origin": "LHR", "destination": "JFK", "departure_date": "2099-01-01"},
                    )
                with self.assertRaisesRegex(ToolError, "No rooms available"):
                    await client.call_tool(
                        "search_hotels",
                        {"city": "Tokyo", "country_code": "JP", "checkin": "2099-01-01", "checkout": "2099-01-02"},
                    )


if __name__ == "__main__":
    unittest.main()
