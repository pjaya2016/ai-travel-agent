import base64
import json
import os
import subprocess
import sys
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from fastmcp import Client
from fastmcp.exceptions import ToolError
from jwt import PyJWKClient
from jwt.exceptions import PyJWKClientConnectionError
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

with patch.dict(
    os.environ,
    {
        "DUFFEL_ACCESS_TOKEN": "duffel_test_placeholder",
        "LITEAPI_KEY": "sand_placeholder",
        "AUTH0_DOMAIN": "dev-cvmn1hwiwn56ul3p.eu.auth0.com",
        "MCP_AUDIENCE": "https://mcp-cv-projects.onrender.com/",
        "RESOURCE_URL": "https://mcp-cv-projects.onrender.com/mcp",
    },
):
    from flights.server import mcp as flights_mcp
    from hotels.server import mcp as hotels_mcp
    from security.auth0 import HTTP_MIDDLEWARE, ISSUER, MCP_AUDIENCE
    from server import mcp, run_server


class Auth0ConfigurationTests(unittest.TestCase):
    def run_config(self, **settings):
        env = os.environ.copy()
        env.update(settings)
        code = (
            "from unittest.mock import patch; "
            "p = patch('dotenv.load_dotenv'); p.start(); "
            "import json, security.auth0 as auth; "
            "print(json.dumps([auth.ISSUER, auth.MCP_AUDIENCE, auth.RESOURCE_URL, "
            "auth.METADATA_URL, auth.jwks_client.uri]))"
        )
        return subprocess.run(
            [sys.executable, "-c", code], env=env, capture_output=True, text=True
        )

    def test_auth0_configuration_is_loaded_from_environment(self):
        result = self.run_config(
            AUTH0_DOMAIN="tenant.example",
            MCP_AUDIENCE="https://api.example/",
            RESOURCE_URL="https://resource.example/mcp",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [
            "https://tenant.example/",
            "https://api.example/",
            "https://resource.example/mcp",
            "https://resource.example/.well-known/oauth-protected-resource/mcp",
            "https://tenant.example/.well-known/jwks.json",
        ])

    def test_missing_and_invalid_configuration_fails(self):
        settings = {
            "AUTH0_DOMAIN": "tenant.example",
            "MCP_AUDIENCE": "https://api.example/",
            "RESOURCE_URL": "https://resource.example/mcp",
        }
        for setting in settings:
            with self.subTest(setting=setting):
                result = self.run_config(**{**settings, setting: ""})
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(f"Set {setting} in the environment or .env", result.stderr)
        result = self.run_config(**{**settings, "RESOURCE_URL": "https://resource.example/other"})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("RESOURCE_URL must be an HTTPS URL ending in /mcp", result.stderr)


class CombinedServerTests(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        cls.private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        cls.public_key = cls.private_key.public_key()

    def token(self, **overrides):
        claims = {
            "sub": "auth0|test",
            "iss": ISSUER,
            "aud": MCP_AUDIENCE,
            "exp": int(datetime.now(timezone.utc).timestamp()) + 300,
        }
        claims.update(overrides)
        return jwt.encode(claims, self.private_key, algorithm="RS256", headers={"kid": "test"})

    def signing_key(self):
        return patch(
            "security.auth0.jwks_client.get_signing_key_from_jwt",
            return_value=SimpleNamespace(key=self.public_key),
        )

    async def test_trip_prompt_is_discoverable_and_accepts_a_request(self):
        async with Client(mcp) as client:
            prompts = {prompt.name: prompt for prompt in await client.list_prompts()}
            result = await client.get_prompt("plan_trip", {"trip_request": "Hotels in Tokyo"})
            without_request = await client.get_prompt("plan_trip")

        self.assertIn("plan_trip", prompts)
        text = result.messages[0].content.text
        self.assertIn("Hotels in Tokyo", text)
        self.assertIn("search_flights and/or search_hotels only as requested", text)
        self.assertIn("sandbox/test offers", text)
        self.assertIn("cannot make bookings", text)
        self.assertIn("ask the user what they need", without_request.messages[0].content.text)

    async def test_http_overview_and_mcp_endpoint(self):
        app = mcp.http_app(middleware=HTTP_MIDDLEWARE)
        with self.signing_key():
            async with app.lifespan(app):
                async with httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=app), base_url="http://localhost"
                ) as client:
                    page = await client.get("/")
                    response = await client.post(
                        "/mcp",
                        headers={
                            "Accept": "application/json, text/event-stream",
                            "Authorization": f"Bearer {self.token()}",
                        },
                        json={
                            "jsonrpc": "2.0",
                            "id": 1,
                            "method": "initialize",
                            "params": {
                                "protocolVersion": "2025-03-26",
                                "capabilities": {},
                                "clientInfo": {"name": "test", "version": "1.0"},
                            },
                        },
                    )

        self.assertEqual(page.status_code, 200)
        self.assertIn("text/html", page.headers["content-type"])
        for expected in (
            "search_flights", "search_hotels", "plan_trip", "/mcp", "sandbox",
            "How a Request Flows", "How it is built", "FastMCP", "Pydantic",
            "HTTPX", "Duffel", "LiteAPI", 'data-scenario="deny"',
        ):
            self.assertIn(expected, page.text)
        self.assertEqual(response.status_code, 200)
        self.assertIn('"serverInfo"', response.text)

    async def test_metadata_and_public_paths(self):
        app = mcp.http_app(middleware=HTTP_MIDDLEWARE)
        async with app.lifespan(app):
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://localhost"
            ) as client:
                for path in (
                    "/.well-known/oauth-protected-resource",
                    "/.well-known/oauth-protected-resource/mcp",
                ):
                    response = await client.get(path)
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.json(), {
                        "resource": "https://mcp-cv-projects.onrender.com/mcp",
                        "authorization_servers": [
                            "https://dev-cvmn1hwiwn56ul3p.eu.auth0.com/"
                        ],
                        "bearer_methods_supported": ["header"],
                    })
                self.assertNotEqual((await client.options("/mcp")).status_code, 401)
                self.assertNotEqual((await client.get("/mcp-extra")).status_code, 401)
                self.assertNotEqual((await client.get("/.well-known/unknown")).status_code, 401)

    async def test_bearer_validation_and_claims(self):
        async def claims_endpoint(request):
            return JSONResponse(request.state.auth_claims)

        app = Starlette(
            routes=[Route("/mcp", claims_endpoint), Route("/mcp/child", claims_endpoint)],
            middleware=HTTP_MIDDLEWARE,
        )
        now = int(datetime.now(timezone.utc).timestamp())
        wrong_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        wrong_signature = jwt.encode(
            {"iss": ISSUER, "aud": MCP_AUDIENCE, "exp": now + 300},
            wrong_key,
            algorithm="RS256",
        )
        no_exp = jwt.encode(
            {"iss": ISSUER, "aud": MCP_AUDIENCE}, self.private_key, algorithm="RS256"
        )
        bad_header = base64.urlsafe_b64encode(
            b'{"alg":"RS256","kid":[]}'
        ).rstrip(b"=").decode()
        bad_kid = ".".join([bad_header, *self.token().split(".")[1:]])
        cases = [
            None,
            "Basic abc",
            "Bearer",
            "Bearer one two",
            "Bearer not-a-jwt",
            f"Bearer {wrong_signature}",
            f"Bearer {jwt.encode({'exp': now + 300}, 'x' * 32, algorithm='HS256')}",
            f"Bearer {bad_kid}",
            f"Bearer {self.token(iss='https://wrong.example/')}",
            f"Bearer {self.token(aud='wrong-audience')}",
            f"Bearer {no_exp}",
            f"Bearer {self.token(exp=None)}",
            f"Bearer {self.token(exp=now - 35)}",
        ]
        with self.signing_key():
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://localhost"
            ) as client:
                for value in cases:
                    with self.subTest(authorization=value):
                        headers = {"Authorization": value} if value is not None else {}
                        response = await client.get("/mcp", headers=headers)
                        self.assertEqual(response.status_code, 401)
                        self.assertEqual(
                            response.headers["www-authenticate"],
                            'Bearer resource_metadata="https://mcp-cv-projects.onrender.com/'
                            '.well-known/oauth-protected-resource/mcp", error="invalid_token"',
                        )
                duplicate = await client.get(
                    "/mcp", headers=[("Authorization", "Bearer one"), ("Authorization", "Bearer two")]
                )
                self.assertEqual(duplicate.status_code, 401)
                self.assertEqual((await client.get("/mcp/child")).status_code, 401)
                for path, token in (
                    ("/mcp", self.token()),
                    ("/mcp/child", self.token(exp=now - 25)),
                ):
                    response = await client.get(path, headers={"Authorization": f"Bearer {token}"})
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.json()["sub"], "auth0|test")

    async def test_jwks_failure_is_unauthorized(self):
        app = mcp.http_app(middleware=HTTP_MIDDLEWARE)
        async with app.lifespan(app):
            for error in (
                PyJWKClientConnectionError("unavailable"),
                json.JSONDecodeError("invalid JWKS", "", 0),
            ):
                with patch("security.auth0.jwks_client.get_signing_key_from_jwt", side_effect=error):
                    async with httpx.AsyncClient(
                        transport=httpx.ASGITransport(app=app), base_url="http://localhost"
                    ) as client:
                        response = await client.post(
                            "/mcp", headers={"Authorization": f"Bearer {self.token()}"}
                        )
                self.assertEqual(response.status_code, 401)
                self.assertEqual(
                    response.headers["www-authenticate"],
                    'Bearer resource_metadata="https://mcp-cv-projects.onrender.com/'
                    '.well-known/oauth-protected-resource/mcp", error="invalid_token"',
                )

    async def test_real_jwks_key_selection(self):
        async def claims_endpoint(request):
            return JSONResponse(request.state.auth_claims)

        app = Starlette(routes=[Route("/mcp", claims_endpoint)], middleware=HTTP_MIDDLEWARE)
        client = PyJWKClient(
            "https://dev-cvmn1hwiwn56ul3p.eu.auth0.com/.well-known/jwks.json",
            cache_keys=True,
        )
        jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(self.public_key))
        jwk["kid"] = "test"
        with patch("security.auth0.jwks_client", client), patch.object(
            client, "fetch_data", return_value={"keys": [jwk]}
        ) as fetch:
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://localhost"
            ) as http:
                token = self.token()
                for _ in range(2):
                    response = await http.get("/mcp", headers={"Authorization": f"Bearer {token}"})
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.json()["sub"], "auth0|test")
        fetch.assert_called_once()

    async def test_expiration_leeway_boundary(self):
        async def claims_endpoint(request):
            return JSONResponse(request.state.auth_claims)

        app = Starlette(routes=[Route("/mcp", claims_endpoint)], middleware=HTTP_MIDDLEWARE)
        now = int(datetime.now(timezone.utc).timestamp())
        cases = [(self.token(exp=now - elapsed), expected) for elapsed, expected in (
            (29, 200), (30, 401), (31, 401)
        )]
        with self.signing_key(), patch("jwt.api_jwt.datetime") as clock:
            clock.now.return_value = datetime.fromtimestamp(now, timezone.utc)
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://localhost"
            ) as client:
                for token, expected in cases:
                    response = await client.get(
                        "/mcp", headers={"Authorization": f"Bearer {token}"}
                    )
                    self.assertEqual(response.status_code, expected)

    def test_server_startup_installs_http_middleware(self):
        with patch.object(mcp, "run") as run:
            run_server()
        self.assertEqual(run.call_args.kwargs["middleware"], HTTP_MIDDLEWARE)
        self.assertEqual(run.call_args.kwargs["transport"], "http")
        self.assertEqual(run.call_args.kwargs["path"], "/mcp")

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
