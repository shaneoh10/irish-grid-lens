import gzip
from datetime import UTC, date, datetime

import pytest

from app.ingest.collector import days_to_fetch, object_key
from app.ingest.datasets import DATASETS
from app.ingest.processor import area_from_key
from app.ingest.sources import AREAS, _decode, url


def test_decode_gzip() -> None:
    assert _decode(gzip.compress(b'{"a": 1}'), "gzip") == b'{"a": 1}'


def test_decode_plain() -> None:
    assert _decode(b'{"a": 1}', None) == b'{"a": 1}'


def test_decode_rejects_unknown_encoding() -> None:
    with pytest.raises(ValueError, match="Unsupported"):
        _decode(b"x", "br")


def test_sources_match_registry() -> None:
    assert set(AREAS) == set(DATASETS)


def test_url_format() -> None:
    assert url("windactual", date(2026, 12, 8)) == (
        "https://www.eirgrid.ie/api/graph-data?area=windactual&region=ALL&date=08%20Dec%202026"
    )


def test_dataset_url_delegates_to_sources() -> None:
    assert DATASETS["fuelmix"].url(date(2026, 12, 8)) == url("fuelmix", date(2026, 12, 8))


def test_midday_fetches_today_only() -> None:
    now = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)
    assert days_to_fetch(now) == [date(2026, 12, 10)]


def test_first_run_after_midnight_also_fetches_yesterday() -> None:
    now = datetime(2026, 12, 10, 0, 5, tzinfo=UTC)
    assert days_to_fetch(now) == [date(2026, 12, 9), date(2026, 12, 10)]


def test_midnight_uses_irish_time_in_summer() -> None:
    # 23:05 UTC in July is 00:05 the next day in Dublin
    now = datetime(2026, 7, 15, 23, 5, tzinfo=UTC)
    assert days_to_fetch(now) == [date(2026, 7, 15), date(2026, 7, 16)]


def test_object_key() -> None:
    run = datetime(2026, 12, 10, 14, 15, tzinfo=UTC)
    assert object_key("windactual", run, date(2026, 12, 10)) == (
        "raw/windactual/2026/12/10/1415_2026-12-10.json"
    )


def test_area_from_key_round_trip() -> None:
    run = datetime(2026, 12, 10, 14, 15, tzinfo=UTC)
    key = object_key("fuelmix", run, date(2026, 12, 9))
    assert area_from_key(key) == "fuelmix"


def test_area_from_key_rejects_other_prefixes() -> None:
    with pytest.raises(ValueError, match="Unexpected S3 key"):
        area_from_key("somewhere/else.json")
