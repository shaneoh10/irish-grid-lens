from typing import Any, cast

from sqlalchemy import CursorResult
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Base


async def save(
    session: AsyncSession,
    model: type[Base],
    records: list[dict[str, Any]],
    *,
    overwrite: bool = False,
) -> int:
    """Insert records. Existing timestamps are skipped, or overwritten if overwrite=True."""
    if not records:
        return 0

    stmt = insert(model).values(records)
    if overwrite:
        columns = {k for k in records[0] if k != "effective_at"}
        stmt = stmt.on_conflict_do_update(
            index_elements=["effective_at"],
            set_={c: stmt.excluded[c] for c in columns},
        )
    else:
        stmt = stmt.on_conflict_do_nothing(index_elements=["effective_at"])

    result = cast(CursorResult[Any], await session.execute(stmt))
    await session.commit()

    return result.rowcount
