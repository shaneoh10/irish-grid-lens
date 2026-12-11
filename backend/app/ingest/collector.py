import logging
import os
from datetime import UTC, date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import boto3

from app.ingest.sources import AREAS, fetch

logger = logging.getLogger()
logger.setLevel(logging.INFO)

DUBLIN = ZoneInfo("Europe/Dublin")


def days_to_fetch(now: datetime) -> list[date]:
    """Today, plus yesterday on the first run after midnight Irish time to catch late rows."""
    local = now.astimezone(DUBLIN)
    if local.hour == 0 and local.minute < 15:
        return [local.date() - timedelta(days=1), local.date()]
    return [local.date()]


def object_key(area: str, run: datetime, day: date) -> str:
    """Keyed by run time (UTC) plus requested day, so no run ever overwrites another."""
    return f"raw/{area}/{run:%Y/%m/%d/%H%M}_{day:%Y-%m-%d}.json"


def handler(event: dict[str, Any], context: Any) -> dict[str, int]:
    s3 = boto3.client("s3")
    bucket = os.environ["RAW_BUCKET"]
    now = datetime.now(UTC)

    stored = 0
    failed: list[str] = []
    for day in days_to_fetch(now):
        for area in AREAS:
            try:
                s3.put_object(
                    Bucket=bucket,
                    Key=object_key(area, now, day),
                    Body=fetch(area, day),
                    ContentType="application/json",
                )
                stored += 1
            except Exception:
                logger.exception("collector failed for %s on %s", area, day)
                failed.append(area)

    logger.info("stored %d objects", stored)
    if failed:
        # One bad dataset doesn't stop the others, but the run still counts as
        # failed so Lambda's error metric and a CloudWatch alarm fires.
        raise RuntimeError(f"collector failed for: {sorted(set(failed))}")
    return {"stored": stored}
