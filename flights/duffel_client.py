import os

import httpx
from dotenv import load_dotenv
import re
load_dotenv()

TOKEN = os.getenv("DUFFEL_ACCESS_TOKEN")
if not TOKEN or not TOKEN.startswith("duffel_test_"):
    raise RuntimeError("Put a TEST token (starts with duffel_test_) in .env")

BASE_URL = "https://api.duffel.com"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Duffel-Version": "v2",
    "Content-Type": "application/json",
    "Accept": "application/json",
}


async def search_offers(
    origin: str,
    destination: str,
    departure_date: str,
    return_date: str | None = None,
    adults: int = 1,
    cabin_class: str = "economy",
) -> list[dict]:
    """Ask Duffel for flight offers and return the raw offer list."""
    slices = [{"origin": origin, "destination": destination, "departure_date": departure_date}]
    if return_date:
        slices.append({"origin": destination, "destination": origin, "departure_date": return_date})

    body = {
        "data": {
            "slices": slices,
            "passengers": [{"type": "adult"} for _ in range(adults)],
            "cabin_class": cabin_class,
        }
    }

    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(
            f"{BASE_URL}/air/offer_requests",
            params={"return_offers": "true"},
            headers=HEADERS,
            json=body,
        )
    response.raise_for_status()
    return response.json()["data"]["offers"]

def _condition(cond: dict | None) -> dict:
    """Turn a Duffel refund/change rule into something easy to read.

    If the airline didn't say, Duffel may leave it out. We return None
    for 'unknown' instead of guessing.
    """
    if not cond:
        return {"allowed": None, "penalty": None}

    penalty = None
    if cond.get("penalty_amount"):
        penalty = f"{cond['penalty_amount']} {cond.get('penalty_currency', '')}".strip()
    return {"allowed": cond.get("allowed"), "penalty": penalty}


def _leg(slice_: dict) -> dict:
    """Summarize one direction of the trip (outbound or return)."""
    segments = slice_["segments"]
    match = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?",  slice_.get("duration"))
    hours, minutes = match.groups() 
    duration = f"{hours}h {minutes}m"
    return {
        "from": segments[0]["origin"]["iata_code"],
        "to": segments[-1]["destination"]["iata_code"],
        "departs": segments[0]["departing_at"],
        "arrives": segments[-1]["arriving_at"],
        "duration": duration,
        "stops": len(segments) - 1,
        "flights": [
            s["marketing_carrier"]["iata_code"] + s["marketing_carrier_flight_number"]
            for s in segments
        ],
    }


def summarize_offer(offer: dict) -> dict:
    """Shrink one big Duffel offer into the fields the AI needs."""
    conditions = offer.get("conditions") or {}
    return {
        "offer_id": offer["id"],
        "airline": offer["owner"]["name"],
        "price": float(offer["total_amount"]),
        "currency": offer["total_currency"],
        "expires_at": offer["expires_at"],
        "legs": [_leg(s) for s in offer["slices"]],
        "refund": _condition(conditions.get("refund_before_departure")),
        "change": _condition(conditions.get("change_before_departure")),
    }