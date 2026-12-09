import asyncio
from datetime import datetime
from zoneinfo import ZoneInfo

import httpx

from app.db import SessionLocal
from app.ingest.datasets import DATASETS
from app.ingest.store import save

DUBLIN = ZoneInfo("Europe/Dublin")


async def main() -> None:
    today = datetime.now(DUBLIN).date()
    async with httpx.AsyncClient(timeout=30) as client, SessionLocal() as session:
        for area, dataset in DATASETS.items():
            try:
                response = await client.get(dataset.url(today))
                response.raise_for_status()
                records = dataset.parse(response.json())
                inserted = await save(session, dataset.model, records, overwrite=dataset.overwrite)
                print(f"{area}: {len(records)} fetched, {inserted} saved")
            except Exception as exc:
                await session.rollback()
                print(f"{area}: FAILED - {exc}")


if __name__ == "__main__":
    asyncio.run(main())
