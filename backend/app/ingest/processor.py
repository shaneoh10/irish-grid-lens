import asyncio
import json
import logging
from typing import Any, cast
from urllib.parse import unquote_plus

import boto3
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

from app.config import get_settings
from app.ingest.pipeline import process

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def area_from_key(key: str) -> str:
    """Keys look like raw/{area}/2026/12/10/1415_2026-12-10.json"""
    parts = key.split("/")
    if len(parts) < 3 or parts[0] != "raw":
        raise ValueError(f"Unexpected S3 key: {key!r}")
    return parts[1]


def _read_object(bucket: str, key: str) -> bytes:
    s3 = boto3.client("s3")
    return cast(bytes, s3.get_object(Bucket=bucket, Key=key)["Body"].read())


async def _process_message(session: AsyncSession, body: str) -> None:
    notification = json.loads(body)
    for record in notification.get("Records", []):  # S3 test events have none
        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])

        raw = await asyncio.to_thread(_read_object, bucket, key)
        payload = cast(dict[str, Any], json.loads(raw))
        parsed, saved = await process(session, area_from_key(key), payload)
        logger.info("%s: %d parsed, %d saved", key, parsed, saved)


async def _handle(event: dict[str, Any]) -> list[dict[str, str]]:
    # NullPool: each invocation runs in a fresh event loop, so pooled
    # connections from a previous warm invocation can't be reused.
    engine = create_async_engine(get_settings().database_url, poolclass=NullPool)
    failures: list[dict[str, str]] = []
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            for message in event["Records"]:
                try:
                    await _process_message(session, message["body"])
                except Exception:
                    logger.exception("failed to process message %s", message["messageId"])
                    await session.rollback()
                    failures.append({"itemIdentifier": message["messageId"]})
    finally:
        await engine.dispose()
    return failures


def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    return {"batchItemFailures": asyncio.run(_handle(event))}
