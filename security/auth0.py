import json
import logging
import os
from urllib.parse import urlsplit

import jwt
from dotenv import load_dotenv
from jwt import PyJWKClient
from jwt.exceptions import PyJWTError
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import Headers
from starlette.middleware import Middleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

load_dotenv()


def _required_setting(name: str) -> str:
    value = os.getenv(name)
    if not value or not value.strip():
        raise RuntimeError(f"Set {name} in the environment or .env")
    return value.strip()


AUTH0_DOMAIN = _required_setting("AUTH0_DOMAIN")
ISSUER = f"https://{AUTH0_DOMAIN}/"
MCP_AUDIENCE = _required_setting("MCP_AUDIENCE")
RESOURCE_URL = _required_setting("RESOURCE_URL")
resource_parts = urlsplit(RESOURCE_URL)
if (
    resource_parts.scheme != "https"
    or not resource_parts.hostname
    or resource_parts.username is not None
    or resource_parts.password is not None
    or resource_parts.path != "/mcp"
    or resource_parts.query
    or resource_parts.fragment
):
    raise RuntimeError("RESOURCE_URL must be an HTTPS URL ending in /mcp")
METADATA_URL = f"{resource_parts.scheme}://{resource_parts.netloc}/.well-known/oauth-protected-resource/mcp"
CHALLENGE = f'Bearer resource_metadata="{METADATA_URL}", error="invalid_token"'

logger = logging.getLogger(__name__)
jwks_client = PyJWKClient(f"{ISSUER}.well-known/jwks.json", cache_keys=True)


class Auth0MCPBearerMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        path = scope.get("path", "")
        if (
            scope["type"] != "http"
            or scope["method"] == "OPTIONS"
            or not (path == "/mcp" or path.startswith("/mcp/"))
        ):
            await self.app(scope, receive, send)
            return

        authorization = Headers(scope=scope).getlist("authorization")
        parts = authorization[0].split() if len(authorization) == 1 else []
        if len(parts) != 2 or parts[0].lower() != "bearer":
            await self._unauthorized(scope, receive, send)
            return

        try:
            header = jwt.get_unverified_header(parts[1])
            if header.get("alg") != "RS256":
                raise jwt.InvalidAlgorithmError("Unexpected signing algorithm")
            if "kid" in header and not isinstance(header["kid"], str):
                raise jwt.DecodeError("Invalid signing key ID")
            signing_key = await run_in_threadpool(jwks_client.get_signing_key_from_jwt, parts[1])
            claims = jwt.decode(
                parts[1],
                signing_key.key,
                algorithms=["RS256"],
                audience=MCP_AUDIENCE,
                issuer=ISSUER,
                leeway=30,
                options={"require": ["exp"]},
            )
        except (PyJWTError, json.JSONDecodeError, UnicodeDecodeError) as exc:
            logger.warning("MCP authentication failed: %s", type(exc).__name__)
            await self._unauthorized(scope, receive, send)
            return

        scope.setdefault("state", {})["auth_claims"] = claims
        await self.app(scope, receive, send)

    @staticmethod
    async def _unauthorized(scope: Scope, receive: Receive, send: Send) -> None:
        response = JSONResponse(
            {"detail": "Unauthorized"},
            status_code=401,
            headers={"WWW-Authenticate": CHALLENGE},
        )
        await response(scope, receive, send)


async def protected_resource_metadata(_request: Request) -> JSONResponse:
    return JSONResponse({
        "resource": RESOURCE_URL,
        "authorization_servers": [ISSUER],
        "bearer_methods_supported": ["header"],
    })


HTTP_MIDDLEWARE = [Middleware(Auth0MCPBearerMiddleware)]
