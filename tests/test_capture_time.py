"""Reading time must follow the newest car-side time stamp of any kind."""
from datetime import datetime, timezone

from euda.data import Dataset
from euda_service import _reading_time


def _ds(items):
    return Dataset.from_json({"vin": "X", "Data": [
        {"key": f"k{i}", "dataFieldName": n, "value": v} for i, (n, v) in enumerate(items)]})


def test_hv_reading_dated_by_newest_timestamp_not_stale_car_captured_time():
    # 2026-12-05: HV 79 % arrived while car_captured_time stayed at 11:05 UTC.
    ds = _ds([
        ("battery_level_HV.value", "79.0"),
        ("car_captured_time", "2026-12-05T11:05:03Z"),
        ("car_captured_utc_timestamp", "2026-12-05T12:15:53Z"),
        ("timestamp", "2026-12-05T12:34:12.208Z"),
    ])
    t = _reading_time(ds, {"createdOn": "2026-12-05T12:40:54Z"})
    assert t == datetime(2026, 12, 5, 12, 34, 12, 208000, tzinfo=timezone.utc).timestamp()


def test_timestamps_after_dataset_creation_are_ignored():
    ds = _ds([
        ("car_captured_time", "2026-12-05T11:05:03Z"),
        ("timestamp", "2026-12-05T13:00:00Z"),
    ])
    t = _reading_time(ds, {"createdOn": "2026-12-05T12:40:54Z"})
    assert t == datetime(2026, 12, 5, 11, 5, 3, tzinfo=timezone.utc).timestamp()
