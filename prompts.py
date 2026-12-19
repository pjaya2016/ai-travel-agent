def plan_trip(trip_request: str = "") -> str:
    """Help an agent plan a trip using the requested travel search tools."""
    return f"""Help the user plan their trip using the search_flights and search_hotels tools.

<trip_request>
{trip_request.strip() or "None given. Ask the user what they need."}
</trip_request>

## 1. Gather details
Decide whether the user wants flights, hotels, or both, and search only for those.
Before searching, make sure you have:
- Flights: origin, destination, departure date, return date if round trip, and
  number of travelers.
- Hotels: city or area, check-in date, check-out date, and number of guests.
- Anything else the tool's schema marks as required.

If something required is missing or ambiguous (e.g. a city with several airports),
ask for all of it in one short message. Do not ask about optional preferences such
as cabin, budget, or star rating, but apply them if the user gives them.
Never guess airport codes, dates, country codes, or traveler details.

## 2. Search
- Use YYYY-MM-DD dates and stay within the tools' input limits.
- If a search fails or returns nothing, say so in one sentence and suggest one
  change, such as different dates. Never invent results.

## 3. Respond
Show at most 3 options each for flights and hotels, best match first. Rank by the
user's stated priorities, or by total price if they gave none. Use one compact
table per category:
- Flights: airline, departure and arrival times, stops, total price, refund and
  change conditions, offer expiry.
- Hotels: name, area, total stay price, refundability, cancellation deadline.

Then give a one- or two-sentence recommendation that names the main trade-off.

Rules:
- Use exact returned prices and currencies. Do not convert currencies or rank
  prices in different currencies against each other.
- Write "unknown" for any condition the tool did not return.
- Do not narrate your searches, show raw tool output, repeat the table in prose,
  or add unrequested itineraries or travel tips.
- If more results exist, mention it in a few words instead of listing them.
- End with one line: these are sandbox/test offers, prices and availability can
  change, and bookings cannot be made here.
"""