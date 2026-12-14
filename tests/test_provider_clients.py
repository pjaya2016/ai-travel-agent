import json
import os
import unittest
from unittest.mock import patch

import httpx

with patch.dict(
    os.environ,
    {"DUFFEL_ACCESS_TOKEN": "duffel_test_placeholder", "LITEAPI_KEY": "sand_placeholder"},
):
    from flights import duffel_client
    from hotels import liteapi_client


class ProviderClientTests(unittest.IsolatedAsyncioTestCase):
    def mock_http(self, handler):
        client_class = httpx.AsyncClient
        transport = httpx.MockTransport(handler)
        return patch(
            "shared_http.httpx.AsyncClient",
            side_effect=lambda **kwargs: client_class(transport=transport, **kwargs),
        )

    async def test_duffel_request_and_offers(self):
        requests = []

        def respond(request):
            requests.append(request)
            return httpx.Response(200, json={"data": {"offers": [{"id": "offer"}]}})

        with self.mock_http(respond):
            offers = await duffel_client.search_offers(
                "LHR", "JFK", "2099-01-01", "2099-01-10", 2, "business"
            )

        self.assertEqual(offers, [{"id": "offer"}])
        request = requests[0]
        self.assertEqual(str(request.url), "https://api.duffel.com/air/offer_requests?return_offers=true")
        self.assertEqual(request.headers["authorization"], duffel_client.HEADERS["Authorization"])
        self.assertEqual(request.headers["duffel-version"], "v2")
        self.assertEqual(request.extensions["timeout"]["read"], 60)
        self.assertEqual(json.loads(request.content), {
            "data": {
                "slices": [
                    {"origin": "LHR", "destination": "JFK", "departure_date": "2099-01-01"},
                    {"origin": "JFK", "destination": "LHR", "departure_date": "2099-01-10"},
                ],
                "passengers": [{"type": "adult"}, {"type": "adult"}],
                "cabin_class": "business",
            }
        })

    async def test_liteapi_request_and_rates(self):
        requests = []

        def respond(request):
            requests.append(request)
            return httpx.Response(200, json={"data": [{"hotelId": "h"}], "hotels": [{"id": "h"}]})

        with self.mock_http(respond):
            result = await liteapi_client.search_rates(
                "Tokyo", "JP", "2099-01-01", "2099-01-03", refundable_only=True
            )

        self.assertEqual(result, {"data": [{"hotelId": "h"}], "hotels": [{"id": "h"}]})
        request = requests[0]
        self.assertEqual(str(request.url), "https://api.liteapi.travel/v3.0/hotels/rates")
        self.assertEqual(request.headers["x-api-key"], liteapi_client.HEADERS["X-API-Key"])
        self.assertEqual(request.extensions["timeout"]["read"], 40)
        self.assertEqual(json.loads(request.content), {
            "cityName": "Tokyo",
            "countryCode": "JP",
            "checkin": "2099-01-01",
            "checkout": "2099-01-03",
            "occupancies": [{"adults": 2}],
            "currency": "USD",
            "guestNationality": "US",
            "limit": 20,
            "includeHotelData": True,
            "maxRatesPerHotel": 10,
            "timeout": 20,
            "refundableRatesOnly": True,
        })

    async def test_provider_http_errors_and_timeouts_propagate(self):
        for search in (
            lambda: duffel_client.search_offers("LHR", "JFK", "2099-01-01"),
            lambda: liteapi_client.search_rates("Tokyo", "JP", "2099-01-01", "2099-01-03"),
        ):
            with self.subTest(provider=search):
                with self.mock_http(lambda request: httpx.Response(503)):
                    with self.assertRaises(httpx.HTTPStatusError) as error:
                        await search()
                self.assertEqual(error.exception.response.status_code, 503)

                def timeout(request):
                    raise httpx.ReadTimeout("timed out", request=request)

                with self.mock_http(timeout):
                    with self.assertRaises(httpx.TimeoutException):
                        await search()

    async def test_liteapi_body_errors(self):
        async def search():
            return await liteapi_client.search_rates("Tokyo", "JP", "2099-01-01", "2099-01-03")

        with self.mock_http(lambda request: httpx.Response(200, json={"error": {"code": 2001}})):
            self.assertEqual(await search(), {"data": [], "hotels": []})
        with self.mock_http(lambda request: httpx.Response(
            200, json={"error": {"code": 4001, "message": "Bad request"}}
        )):
            with self.assertRaisesRegex(liteapi_client.LiteAPIError, "LiteAPI error 4001: Bad request"):
                await search()


if __name__ == "__main__":
    unittest.main()
