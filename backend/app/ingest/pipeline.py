from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.ingest.datasets import DATASETS
from app.ingest.store import save


async def process(session: AsyncSession, area: str, payload: dict[str, Any]) -> tuple[int, int]:
    """Parse one raw EirGrid payload and store it. Returns (parsed, newly saved)."""
    dataset = DATASETS[area]
    records = dataset.parse(payload)
    saved = await save(session, dataset.model, records, overwrite=dataset.overwrite)
    return len(records), saved
