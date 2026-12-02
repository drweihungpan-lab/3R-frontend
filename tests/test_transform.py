"""Check how the backend's JSON is turned into a table and barplot columns."""

from transform import chart_columns, first_table

DEVICES = {"devices": [{"device_id": "DEV-A", "limit_date": "2026-06-30"}]}


def test_first_table_finds_nested_records():
    assert first_table(DEVICES) == DEVICES["devices"]


def test_barplot_uses_first_text_and_first_numeric_column():
    rows = [
        {"device_id": "DEV-A", "mean_daily_count": 174.0, "nonzero_days": 9},
        {"device_id": "DEV-B", "mean_daily_count": 209.94, "nonzero_days": 10},
    ]
    assert chart_columns(rows) == ("device_id", "mean_daily_count")


def test_no_barplot_without_a_numeric_column():
    assert chart_columns(DEVICES["devices"]) is None


def test_true_and_false_are_not_bar_heights():
    assert chart_columns([{"device_id": "DEV-A", "ok": True}]) is None
