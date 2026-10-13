"""Demonstrate the patient dataset audit and save the cleaned records."""

from pathlib import Path

import pandas as pd

from patient_dataset import PatientDataset


def main():
    """Inspect the supplied dataset, clean a copy, and export both results."""
    assignment_folder = Path(__file__).resolve().parent
    output_folder = assignment_folder / "output"

    try:
        # This statement calls __init__; it is not inside the class constructor.
        dataset = PatientDataset(assignment_folder / "data" / "patients_messy.csv")
        report = dataset.audit()
        print("Patient Dataset Audit")
        print("Original rows:", report["row_count"])
        print("Original columns:", report["column_count"])
        print("Missing counts:", report["missing_counts"])
        print("Exact duplicates to remove:", report["exact_duplicate_count"])
        print("Repeated IDs after exact deduplication:", report["repeated_id_count"])
        print("Invalid values:", report["invalid_value_counts"])
        print("Nonnumeric values:", report["nonnumeric_counts"])
        print("Original department labels:", report["department_labels"])

        clean = dataset.cleaned()
        print("\nCleaning completed")
        print("Cleaned rows:", len(clean))
        print("Age values imputed:", int(clean["age_imputed"].sum()))
        print("Heart-rate values imputed:", int(clean["heart_rate_imputed"].sum()))
        print("\nFirst ten cleaned records:")
        print(clean.head(10).to_string(index=False))

        dataset.save_audit(output_folder / "audit.json")
        clean.to_csv(output_folder / "patients_clean.csv", index=False)
        print("\nSaved: output/audit.json")
        print("Saved: output/patients_clean.csv")
        return 0

    except FileNotFoundError as error:
        print(f"File not found. Check the CSV location: {error}")
    except pd.errors.EmptyDataError:
        print("The input CSV is empty. Supply a header and patient records.")
    except pd.errors.ParserError as error:
        print(f"The CSV could not be parsed. Check its structure: {error}")
    except ValueError as error:
        print(f"Dataset validation failed: {error}")
    except OSError as error:
        print(f"Unable to read or write a file: {error}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

