from typing import Annotated

from pydantic import Field

Airport = Annotated[str, Field(pattern=r"^[A-Z]{3}$", description="3-letter IATA airport code, e.g. LHR")]
Date = Annotated[str, Field(pattern=r"^\d{4}-\d{2}-\d{2}$", description="Date as YYYY-MM-DD")]
CountryCode = Annotated[str, Field(pattern=r"^[A-Z]{2}$", description="2-letter ISO country code, e.g. JP")]
Currency = Annotated[str, Field(pattern=r"^[A-Z]{3}$", description="3-letter currency code, e.g. USD")]
