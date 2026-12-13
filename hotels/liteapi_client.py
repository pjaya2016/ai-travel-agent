from datetime import date
import os

import httpx
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("LITEAPI_KEY")
if not API_KEY or not API_KEY.startswith("sand_"):
    raise RuntimeError("Put a SANDBOX key (starts with sand_) in .env as LITEAPI_KEY")

BASE_URL = "https://api.liteapi.travel/v3.0"
HEADERS = {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json",
    "Accept": "application/json",
}

NO_AVAILABILITY = 2001  # LiteAPI's error code for "no rooms found"
MAX_RATES_PER_HOTEL = 10


class LiteAPIError(Exception):
    """LiteAPI answered 200 OK but reported an error inside the body."""


async def search_rates(
    city_name: str,
    country_code: str,
    checkin: str,
    checkout: str,
    adults: int = 2,
    currency: str = "USD",
    guest_nationality: str = "US",
    max_hotels: int = 20,
    refundable_only: bool = False,
) -> dict:
    """Ask LiteAPI for hotel rates in a city. Returns {"data": [...], "hotels": [...]}."""
    body = {
        "cityName": city_name,
        "countryCode": country_code,
        "checkin": checkin,
        "checkout": checkout,
        "occupancies": [{"adults": adults}],
        "currency": currency,
        "guestNationality": guest_nationality,
        "limit": max_hotels,
        "includeHotelData": True,
        "maxRatesPerHotel": MAX_RATES_PER_HOTEL,
        "timeout": 20,
    }
    if refundable_only:
        body["refundableRatesOnly"] = True

    async with httpx.AsyncClient(timeout=40) as client:
        response = await client.post(f"{BASE_URL}/hotels/rates", headers=HEADERS, json=body)
    response.raise_for_status()

    result = response.json()
    error = result.get("error")
    if error:
        if error.get("code") == NO_AVAILABILITY:
            return {"data": [], "hotels": []}
        raise LiteAPIError(f"LiteAPI error {error.get('code')}: {error.get('message')}")

    return {"data": result.get("data", []), "hotels": result.get("hotels", [])}

def _price(room_type: dict) -> float:
    """The total price of one room type."""
    return float(room_type["offerRetailRate"]["amount"])


def _cheapest_room(entry: dict) -> dict | None:
    """The cheapest room type for one hotel, or None if it has none."""
    rooms = entry.get("roomTypes") or []
    return min(rooms, key=_price) if rooms else None


def _refundable(tag: str | None) -> bool | None:
    """RFN -> True, NRFN -> False, anything else -> None (unknown)."""
    return {"RFN": True, "NRFN": False}.get(tag)


def _cancel_rules(policies: dict) -> list[dict]:
    """The first few cancellation deadlines and their fees."""
    infos = policies.get("cancelPolicyInfos") or []
    return [
        {
            "from": info.get("cancelTime"),
            "fee": f"{info.get('amount')} {info.get('currency', '')}".strip(),
        }
        for info in infos[:3]
    ]


def summarize_hotel(entry: dict, info: dict, nights: int) -> dict:
    """Shrink one hotel's raw rates + details into what the AI needs."""
    room = _cheapest_room(entry)
    rate = room["rates"][0]
    total = _price(room)
    policies = rate.get("cancellationPolicies") or {}
    return {
        "hotel_id": entry["hotelId"],
        "name": info.get("name", "(unknown hotel)"),
        "address": info.get("address"),
        "stars": info.get("stars"),
        "rating": info.get("rating"),
        "offer_id": room["offerId"],
        "room": rate.get("name"),
        "board": rate.get("boardName"),
        "total_price": total,
        "price_per_night": round(total / nights, 2),
        "currency": room["offerRetailRate"].get("currency"),
        "refundable": _refundable(policies.get("refundableTag")),
        "cancel_rules": _cancel_rules(policies),
    }


def pick_cheapest(result: dict, checkin: str, checkout: str, max_results: int = 5) -> list[dict]:
    """Match prices to hotel details, sort by cheapest room, summarize the top few."""
    nights = (date.fromisoformat(checkout) - date.fromisoformat(checkin)).days
    info_by_id = {h["id"]: h for h in result["hotels"]}

    priced = [e for e in result["data"] if _cheapest_room(e)]
    priced.sort(key=lambda e: _price(_cheapest_room(e)))

    return [
        summarize_hotel(e, info_by_id.get(e["hotelId"], {}), nights)
        for e in priced[:max_results]
    ]