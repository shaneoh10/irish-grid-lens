import time
from datetime import date
from urllib.parse import quote

import httpx

BASE_URL = "https://www.eirgrid.ie/api/graph-data"

# Must match the keys of DATASETS (a test enforces this)
AREAS = (
    "demandactual",
    "demandforecast",
    "fuelmix",
    "windactual",
    "solaractual",
    "co2emission",
)

RETRIES = 3


def url(area: str, day: date) -> str:
    # strftime %b is locale-dependent; Lambda and CI both use English
    return f"{BASE_URL}?area={area}&region=ALL&date={quote(day.strftime('%d %b %Y'))}"


def fetch(area: str, day: date, timeout: float = 30) -> bytes:
    """Fetch one raw payload, retrying transient failures.

    A missed fuel mix snapshot can't be backfilled, so a blip shouldn't cost one.
    """
    for attempt in range(1, RETRIES + 1):
        try:
            response = httpx.get(url(area, day), timeout=timeout)
            response.raise_for_status()
            return response.content
        except httpx.HTTPStatusError as exc:
            # Retry server errors only; a 4xx won't fix itself
            if exc.response.status_code < 500 or attempt == RETRIES:
                raise
        except httpx.TransportError:
            if attempt == RETRIES:
                raise
        time.sleep(2 * attempt)
    raise RuntimeError("unreachable")
