"""Load, inspect, and clean synthetic patient records."""

import json
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = ["patient_id", "age", "heart_rate", "department"]
NUMERIC_RANGES = {"age": (0, 120), "heart_rate": (30, 220)}
DEPARTMENT_MAPPING = {
    "GEN MED": "GENERAL MEDICINE",
    "GENERAL MED": "GENERAL MEDICINE",
    "GENERAL-MED": "GENERAL MEDICINE",
    "CARDIO": "CARDIOLOGY",
}


class PatientDataset:
    """Keep original records and return independent audit and cleaning results."""

    def __init__(self, path):
        """Load a CSV and preserve patient identifiers as strings."""
        self.path = Path(path)
        self.raw = pd.read_csv(
            self.path,
            dtype={"patient_id": "string"},
            na_values=["", "missing", "N/A", "-"],
        )

    def validate_required(self, columns):
        """Raise ValueError listing any required columns that are absent."""
        missing = [column for column in columns if column not in self.raw.columns]
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(missing)}")

    def audit(self):
        """Return JSON-compatible counts and labels from the original data."""
        self.validate_required(REQUIRED_COLUMNS)

        # Remove exact duplicates only in this temporary inspection object.
        unique_rows = self.raw.drop_duplicates()
        ids = unique_rows["patient_id"].astype("string").str.strip()
        valid_ids = ids[ids.notna() & ids.ne("")]
        invalid_counts = {}
        nonnumeric_counts = {}

        for column, (minimum, maximum) in NUMERIC_RANGES.items():
            values = pd.to_numeric(self.raw[column], errors="coerce")
            invalid = values.notna() & ~values.between(minimum, maximum)
            nonnumeric = self.raw[column].notna() & values.isna()
            invalid_counts[column] = int(invalid.sum())
            nonnumeric_counts[column] = int(nonnumeric.sum())

        return {
            "row_count": int(len(self.raw)),
            "column_count": int(len(self.raw.columns)),
            "missing_counts": {
                column: int(count)
                for column, count in self.raw.isna().sum().items()
            },
            "exact_duplicate_count": int(self.raw.duplicated().sum()),
            "repeated_id_count": int(valid_ids.duplicated().sum()),
            "invalid_value_counts": invalid_counts,
            "nonnumeric_counts": nonnumeric_counts,
            "department_labels": (
                self.raw["department"].dropna().astype("string").unique().tolist()
            ),
        }

    def cleaned(self):
        """Return an independent cleaned copy with Boolean imputation flags."""
        self.validate_required(REQUIRED_COLUMNS)
        clean = self.raw.copy(deep=True)
        clean = clean.drop_duplicates().reset_index(drop=True)

        clean["patient_id"] = clean["patient_id"].astype("string").str.strip()
        missing_ids = clean["patient_id"].isna() | clean["patient_id"].eq("")
        if missing_ids.any():
            raise ValueError("Patient IDs must not be missing or empty.")
        repeated_ids = clean["patient_id"].duplicated(keep=False)
        if repeated_ids.any():
            ids = clean.loc[repeated_ids, "patient_id"].unique().tolist()
            raise ValueError(f"Conflicting repeated patient IDs require review: {ids}")

        clean["department"] = (
            clean["department"]
            .astype("string")
            .str.strip()
            .str.upper()
            .replace(DEPARTMENT_MAPPING)
            .replace("", pd.NA)
            .fillna("Unknown")
        )

        for column, (minimum, maximum) in NUMERIC_RANGES.items():
            # Float storage permits missing values and fractional medians.
            clean[column] = pd.to_numeric(clean[column], errors="coerce").astype(
                "float64"
            )
            invalid = ~clean[column].between(minimum, maximum)
            clean.loc[invalid, column] = float("nan")
            clean[f"{column}_imputed"] = clean[column].isna()
            if not clean[column].notna().any():
                raise ValueError(f"No valid {column} values available for a median.")
            median = clean[column].median()
            clean[column] = clean[column].fillna(median)

        return clean

    def save_audit(self, path):
        """Write the original-data audit as readable UTF-8 JSON."""
        report = self.audit()
        output_path = Path(path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=4, ensure_ascii=False, allow_nan=False)

