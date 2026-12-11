import urllib.request
from datetime import date
from typing import cast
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


def url(area: str, day: date) -> str:
    # strftime %b is locale-dependent; Lambda and CI both use English
    return f"{BASE_URL}?area={area}&region=ALL&date={quote(day.strftime('%d %b %Y'))}"


def fetch(area: str, day: date, timeout: int = 30) -> bytes:
    request = urllib.request.Request(url(area, day), headers={"User-Agent": "irish-grid-lens/0.1"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return cast(bytes, response.read())
