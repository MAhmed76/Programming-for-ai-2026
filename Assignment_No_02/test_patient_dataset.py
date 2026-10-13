"""Check the assignment solution using ordinary assertions and temporary CSVs."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from patient_dataset import PatientDataset, REQUIRED_COLUMNS


BASE = Path(__file__).resolve().parent


def supplied_dataset():
    """Return a fresh object for the supplied source file."""
    return PatientDataset(BASE / "data" / "patients_messy.csv")


def expect_value_error(action, expected_text):
    """Fail unless the action raises ValueError with the expected explanation."""
    try:
        action()
    except ValueError as error:
        assert expected_text in str(error), str(error)
    else:
        raise AssertionError("Expected ValueError was not raised.")


def test_missing_columns():
    """Verify that the missing column is identified by name."""
    with TemporaryDirectory() as folder:
        path = Path(folder) / "missing_column.csv"
        path.write_text("patient_id,age,department\nP1,45,Cardiology\n", encoding="utf-8")
        dataset = PatientDataset(path)
        expect_value_error(lambda: dataset.validate_required(REQUIRED_COLUMNS), "heart_rate")


def test_original_audit():
    """Verify original counts before cleaning and numeric conversions."""
    report = supplied_dataset().audit()
    assert report["row_count"] == 100
    assert report["column_count"] == 4
    assert report["exact_duplicate_count"] == 1
    assert report["repeated_id_count"] == 0
    assert report["missing_counts"] == {
        "patient_id": 0, "age": 6, "heart_rate": 7, "department": 1
    }
    assert report["invalid_value_counts"] == {"age": 4, "heart_rate": 2}
    assert report["nonnumeric_counts"] == {"age": 1, "heart_rate": 1}
    assert " General-Med" in report["department_labels"]


def test_duplicate_removal():
    """Verify that only the exact duplicate is removed."""
    clean = supplied_dataset().cleaned()
    assert len(clean) == 99
    assert clean["patient_id"].is_unique
    assert clean.index.tolist() == list(range(99))


def test_ranges():
    """Check the cleaned numeric ranges and absence of missing values."""
    clean = supplied_dataset().cleaned()
    assert clean["age"].between(0, 120).all()
    assert clean["heart_rate"].between(30, 220).all()
    assert not clean[["age", "heart_rate"]].isna().any().any()


def test_medians_and_flags():
    """Verify medians, every flagged fill, and invalid-value corrections."""
    clean = supplied_dataset().cleaned()
    assert int(clean["age_imputed"].sum()) == 11
    assert int(clean["heart_rate_imputed"].sum()) == 9
    assert clean.loc[clean["age_imputed"], "age"].eq(52).all()
    assert clean.loc[clean["heart_rate_imputed"], "heart_rate"].eq(80.5).all()
    assert clean.loc[clean["patient_id"].eq("P1004"), "age"].item() == 52
    assert clean["age_imputed"].dtype == bool
    assert clean["heart_rate_imputed"].dtype == bool


def test_conflicting_ids():
    """Reject non-identical rows whose stripped identifiers match."""
    with TemporaryDirectory() as folder:
        path = Path(folder) / "conflict.csv"
        path.write_text(
            "patient_id,age,heart_rate,department\nP1,45,78,Cardiology\n P1 ,46,78,Cardiology\n",
            encoding="utf-8",
        )
        dataset = PatientDataset(path)
        assert dataset.audit()["repeated_id_count"] == 1
        expect_value_error(dataset.cleaned, "Conflicting repeated patient IDs")


def test_original_preserved():
    """Verify that auditing and cleaning do not alter the original DataFrame."""
    dataset = supplied_dataset()
    before = dataset.raw.copy(deep=True)
    report_before = dataset.audit()
    dataset.cleaned()
    pd.testing.assert_frame_equal(dataset.raw, before)
    assert dataset.audit() == report_before


def test_independent_result():
    """Verify that editing one cleaned result affects neither raw nor another result."""
    dataset = supplied_dataset()
    before = dataset.raw.copy(deep=True)
    first = dataset.cleaned()
    second = dataset.cleaned()
    first.loc[0, "age"] = 999
    first.loc[0, "department"] = "CHANGED"
    pd.testing.assert_frame_equal(dataset.raw, before)
    assert second.loc[0, "age"] == 45
    assert second.loc[0, "department"] == "GENERAL MEDICINE"


def test_json_export():
    """Verify parent-folder creation and an exact JSON round trip."""
    dataset = supplied_dataset()
    with TemporaryDirectory() as folder:
        path = Path(folder) / "new" / "nested" / "audit.json"
        dataset.save_audit(path)
        with path.open(encoding="utf-8") as file:
            loaded = json.load(file)
        assert loaded == dataset.audit()
        clean = dataset.cleaned()
        csv_path = Path(folder) / "clean.csv"
        clean.to_csv(csv_path, index=False)
        reloaded = pd.read_csv(csv_path, dtype={"patient_id": "string"})
        assert reloaded.shape == clean.shape
        assert reloaded["patient_id"].tolist() == clean["patient_id"].tolist()
        assert reloaded["age_imputed"].tolist() == clean["age_imputed"].tolist()
        assert reloaded["heart_rate_imputed"].tolist() == clean["heart_rate_imputed"].tolist()


def test_departments_and_boundaries():
    """Verify department mappings, Unknown labels, and inclusive endpoints."""
    clean = supplied_dataset().cleaned()
    assert set(clean["department"]) == {
        "GENERAL MEDICINE", "CARDIOLOGY", "NEUROLOGY", "ORTHOPEDICS", "Unknown"
    }
    assert int(clean["department"].eq("Unknown").sum()) == 2
    for patient, column, value in [
        ("P1020", "age", 0), ("P1040", "age", 120),
        ("P1060", "heart_rate", 30), ("P1080", "heart_rate", 220),
    ]:
        row = clean.loc[clean["patient_id"].eq(patient)].iloc[0]
        assert row[column] == value
        assert not row[f"{column}_imputed"]


def test_failure_cases():
    """Check missing IDs, unavailable medians, and a missing input file."""
    with TemporaryDirectory() as folder:
        path = Path(folder) / "case.csv"
        path.write_text("patient_id,age,heart_rate,department\n,45,78,Cardiology\n", encoding="utf-8")
        expect_value_error(PatientDataset(path).cleaned, "missing or empty")
        path.write_text("patient_id,age,heart_rate,department\nP1,unknown,78,Cardiology\n", encoding="utf-8")
        expect_value_error(PatientDataset(path).cleaned, "No valid age")
        path.write_text("patient_id,age,heart_rate,department\nP1,45,250,Cardiology\n", encoding="utf-8")
        expect_value_error(PatientDataset(path).cleaned, "No valid heart_rate")
        try:
            PatientDataset(Path(folder) / "does_not_exist.csv")
        except FileNotFoundError:
            pass
        else:
            raise AssertionError("A missing file must raise FileNotFoundError.")


def test_personal_cases():
    """Check the hand-calculated predictions for the five personal records."""
    dataset = PatientDataset(BASE / "data" / "personal_cases.csv")
    report = dataset.audit()
    clean = dataset.cleaned()
    assert report["invalid_value_counts"] == {"age": 1, "heart_rate": 1}
    assert report["nonnumeric_counts"] == {"age": 1, "heart_rate": 0}
    assert clean.loc[clean["age_imputed"], "age"].eq(20).all()
    assert clean.loc[clean["heart_rate_imputed"], "heart_rate"].eq(90).all()
    assert int(clean["age_imputed"].sum()) == 3
    assert int(clean["heart_rate_imputed"].sum()) == 2


def main():
    """Run all assertion-based test groups."""
    tests = [
        test_missing_columns, test_original_audit, test_duplicate_removal,
        test_ranges, test_medians_and_flags, test_conflicting_ids,
        test_original_preserved, test_independent_result, test_json_export,
        test_departments_and_boundaries, test_failure_cases, test_personal_cases,
    ]
    for test in tests:
        test()
    print(f"All tests passed ({len(tests)} test groups).")


if __name__ == "__main__":
    main()

