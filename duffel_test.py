import os

import httpx
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DUFFEL_ACCESS_TOKEN")
if not TOKEN or not TOKEN.startswith("duffel_test_"):
    raise SystemExit("Put a TEST token (starts with duffel_test_) in .env")

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Duffel-Version": "v2",
    "Content-Type": "application/json",
    "Accept": "application/json",
}

# An "offer request" = a flight search
body = {
    "data": {
        "slices": [
            {"origin": "LHR", "destination": "JFK", "departure_date": "2027-02-15"},
            {"origin": "JFK", "destination": "LHR", "departure_date": "2027-02-22"}
        ],
        "passengers": [{"type": "adult"}],
        "cabin_class": "economy",
    }
}

response = httpx.post(
    "https://api.duffel.com/air/offer_requests?return_offers=true",
    headers=HEADERS,
    json=body,
    timeout=60,  # airlines can take a while to answer
)
print("Status:", response.status_code)
response.raise_for_status()

offers = response.json()["data"]["offers"]
print(f"Got {len(offers)} offers\n")

for offer in offers[:5]:
    airline = offer["owner"]["name"]
    price = f"{offer['total_amount']} {offer['total_currency']}"
    print(f"{airline:25} {price:>12}   expires {offer['expires_at']}")