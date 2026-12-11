import asyncio
import json
from datetime import datetime
from typing import Any, cast
from zoneinfo import ZoneInfo

from app.db import SessionLocal
from app.ingest.pipeline import process
from app.ingest.sources import AREAS, fetch

DUBLIN = ZoneInfo("Europe/Dublin")


async def main() -> None:
    today = datetime.now(DUBLIN).date()
    async with SessionLocal() as session:
        for area in AREAS:
            try:
                raw = await asyncio.to_thread(fetch, area, today)
                payload = cast(dict[str, Any], json.loads(raw))
                parsed, saved = await process(session, area, payload)
                print(f"{area}: {parsed} fetched, {saved} saved")
            except Exception as exc:
                await session.rollback()
                print(f"{area}: FAILED - {exc}")


if __name__ == "__main__":
    asyncio.run(main())
