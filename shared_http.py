import httpx


async def post_json(
    url: str,
    *,
    headers: dict[str, str],
    body: object,
    timeout: float,
    params: dict[str, str] | None = None,
) -> httpx.Response:
    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.post(url, params=params, headers=headers, json=body)
    response.raise_for_status()
    return response
