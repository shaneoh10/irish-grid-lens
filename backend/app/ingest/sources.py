import gzip
import time
import urllib.error
import urllib.request
from datetime import date
from urllib.parse import quote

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

# EirGrid's API returns a 500 unless the client asks for a compressed response
HEADERS = {
    "User-Agent": "irish-grid-pulse/0.1",
    "Accept-Encoding": "gzip",
}


def url(area: str, day: date) -> str:
    # strftime %b is locale-dependent; Lambda and CI both use English
    return f"{BASE_URL}?area={area}&region=ALL&date={quote(day.strftime('%d %b %Y'))}"


def _decode(body: bytes, encoding: str | None) -> bytes:
    if encoding == "gzip":
        return gzip.decompress(body)
    if encoding in (None, "", "identity"):
        return body
    raise ValueError(f"Unsupported Content-Encoding: {encoding!r}")


def fetch(area: str, day: date, timeout: int = 30) -> bytes:
    """
    Fetch one raw payload, retrying transient failures.
    A missed fuel mix snapshot can't be backfilled, so a blip shouldn't cost one.
    """
    request = urllib.request.Request(url(area, day), headers=HEADERS)
    for attempt in range(1, RETRIES + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return _decode(response.read(), response.headers.get("Content-Encoding"))
        except urllib.error.HTTPError as exc:
            # Retry server errors only; a 4xx won't fix itself
            if exc.code < 500 or attempt == RETRIES:
                raise
        except urllib.error.URLError:
            if attempt == RETRIES:
                raise
        time.sleep(2 * attempt)
    raise RuntimeError("unreachable")
