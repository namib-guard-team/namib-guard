from datetime import datetime, timezone

from app.services.data_validator import DataValidator, Record, demo_dataset

T = datetime(2026, 12, 4, 10, 0, tzinfo=timezone.utc)


def test_demo_dataset_is_reproducible():
    a, b = demo_dataset(42), demo_dataset(42)
    assert [(r.ref, r.value) for r in a] == [(r.ref, r.value) for r in b]


def test_detects_duplicate_outlier_and_missing():
    report = DataValidator().validate(demo_dataset(42))
    kinds = {(f.record_ref, f.kind) for f in report.findings}
    assert ("HR-03", "outlier") in kinds  # 300 bpm impossible
    assert ("BT-06", "missing") in kinds
    assert ("BT-08", "outlier") in kinds  # pic isolé 41.9 °C
    assert ("HR-07b", "duplicate") in kinds


def test_missing_value_is_never_invented():
    report = DataValidator().validate(demo_dataset(42))
    missing = [f for f in report.findings if f.kind == "missing"]
    assert missing and all(f.proposed_value is None and f.proposed_action == "review" for f in missing)
    corrected_bt06 = next(r for r in report.corrected if r.ref == "BT-06")
    assert corrected_bt06.value is None


def test_original_data_is_not_modified_and_after_is_cleaner():
    records = demo_dataset(42)
    snapshot = [(r.ref, r.value) for r in records]
    report = DataValidator().validate(records)
    assert [(r.ref, r.value) for r in records] == snapshot
    assert report.before["heart_rate"]["max"] == 300
    assert report.after["heart_rate"]["max"] < 120
    assert report.after["heart_rate"]["count"] == report.before["heart_rate"]["count"] - 1


def test_outlier_without_valid_neighbours_goes_to_review():
    records = [Record("X", "heart_rate", 500, T)]
    f = DataValidator().validate(records).findings[0]
    assert f.kind == "outlier" and f.proposed_action == "review" and f.proposed_value is None
