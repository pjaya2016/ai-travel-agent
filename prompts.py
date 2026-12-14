def plan_trip(trip_request: str = "") -> str:
    """Help an agent plan a trip using the requested travel search tools."""
    return f"""Help the user plan their trip using the available travel MCP tools.

User's trip request: {trip_request or "(ask the user what they need)"}

- Determine whether the user wants flights, hotels, or both. Ask for missing
  information needed by the requested tools before searching. Do not invent
  airport codes, dates, country codes, or traveler details.
- Use search_flights and/or search_hotels only as requested. Dates must use
  YYYY-MM-DD. Respect the tools' input limits and report errors or unavailable
  results rather than inventing alternatives.
- Compare the returned options using their actual prices and currencies.
  For flights, include expiry, itinerary, and refund and change conditions.
  For hotels, include total stay price, refundability, and cancellation rules.
  Clearly state when any condition is unknown.
- Prices and availability can change; re-check before any booking. These are
  sandbox/test offers, and this server cannot make bookings.
"""
