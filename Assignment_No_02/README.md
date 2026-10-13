# Assignment 2 — Patient Dataset Audit Toolkit

Instructor reference solution for Programming for AI, Fall 2026, CLO1.
The program inspects 100 synthetic patient records, cleans an independent copy,
and exports the original-data audit and the cleaned records. It makes no diagnoses.

## Files

| File | Purpose |
|---|---|
| `patient_dataset.py` | PatientDataset class and cleaning rules |
| `demo.py` | Display results and save outputs; handle expected failures |
| `test_patient_dataset.py` | Ordinary assertions in 12 test groups |
| `data/patients_messy.csv` | Unmodified supplied 100-row input |
| `data/personal_cases.csv` | Five small records for hand calculations |
| `output/audit.json` | Audit of the original loaded data |
| `output/patients_clean.csv` | Independent cleaned records and imputation flags |
| `AI_USE.md` | Honest account of AI assistance for this reference package |

## Setup and run

Extract the `Assignment_02` folder into the existing `Programming-for-AI-2026`
repository. Use its shared environment; do not create a nested `.venv`.
If Pandas is not already installed, run `uv add pandas` at the repository root.

```bash
uv run python Assignment_02/demo.py
uv run python Assignment_02/test_patient_dataset.py
```

The demo resolves its data path relative to its own file, so changing the terminal's
working directory does not change where it searches for the input. The constructor
also accepts a supplied string path and converts it to `pathlib.Path`.

## Validation and cleaning rules

Required columns: `patient_id`, `age`, `heart_rate`, `department`.
IDs use the Pandas string type. Missing markers are `""`, `missing`, `N/A`, and `-`.
Remove exact duplicate rows before checking stripped IDs. Reject missing, empty,
or conflicting repeated IDs with ValueError.

Strip and uppercase departments. Map GEN MED, GENERAL MED, and GENERAL-MED to
GENERAL MEDICINE; map CARDIO to CARDIOLOGY. Missing and empty labels become Unknown.
NEUROLOGY and ORTHOPEDICS remain unchanged after uppercasing.

Convert numeric fields with `errors="coerce"`. Accept age 0–120 and heart rate
30–220, inclusive. These are exercise bounds, not clinical normal ranges.
Replace out-of-range values with missing values, flag every value needing filling,
and fill from that column's valid median after exact duplicate removal.
Raise ValueError if a median cannot be calculated. Original records are preserved.

## Supplied dataset — expected and verified results

| Measure | Expected | Verified |
|---|---:|---:|
| Original rows | 100 | 100 |
| Original columns | 4 | 4 |
| Exact duplicate count | 1 | 1 |
| Repeated IDs after exact deduplication | 0 | 0 |
| Cleaned rows | 99 | 99 |
| Invalid age values | 4 | 4 |
| Invalid heart-rate values | 2 | 2 |
| Nonnumeric age entries | 1 | 1 |
| Nonnumeric heart-rate entries | 1 | 1 |
| Age median used for filling | 52 | 52 |
| Heart-rate median used for filling | 80.5 | 80.5 |
| Age values imputed | 11 | 11 |
| Heart-rate values imputed | 9 | 9 |

Raw missing counts: patient_id 0, age 6, heart_rate 7, department 1.
The whitespace-only department is not missing at loading; it becomes Unknown
after stripping. Hence two cleaned records have department Unknown.
The duplicated P1003 row contains a missing heart rate, so removing that row also
reduces the number of missing heart-rate entries before filling.

## Personal cases — predictions and verified results

Valid ages are [0, 40]; their median is (0 + 40) / 2 = 20.
Valid heart rates are [30, 90, 110]; their median is 90.
Age 130 and heart rate 250 are excluded before these calculations.

| Item | Hand-calculated prediction | Verified result |
|---|---|---|
| Invalid age and heart-rate counts | 1 each | 1 each |
| Age median | 20 | 20 |
| Heart-rate median | 90 | 90 |
| Age and heart-rate imputation counts | 3 and 2 | 3 and 2 |
| Gen Med and General-Med | GENERAL MEDICINE | GENERAL MEDICINE |
| CARDIO and spaced lowercase cardio | CARDIOLOGY | CARDIOLOGY |

These are instructor reference calculations, not a claim about a student's
independent prediction process.

## Five decisions explained

1. A deep copy lets cleaning update its own data without changing `self.raw`.
2. Remove exact duplicates first so a redundant identical record is not treated
   as a conflicting repeated ID. Different records sharing an ID need investigation.
3. `errors="coerce"` converts unparseable entries to missing numeric values.
4. Invalid measurements are excluded before medians so they cannot influence fill values.
5. Boolean imputation flags distinguish supplied measurements from substituted values.

## Exceptions and exports

Reusable class methods return results or raise errors. The demo handles missing
files, empty CSVs, CSV parser errors, validation failures, and file-access errors.
`save_audit()` creates the parent folder and uses `json.dump` with indentation.
Counts are ordinary Python integers; labels are strings. No `default=str` is used.
The saved audit describes `self.raw` even after `cleaned()` is called.

## Limitations

- Fixed label mappings do not recognize every possible department name.
- Median filling can reduce variation and does not reconstruct an actual observation.
- Repeated IDs are rejected rather than reconciled automatically.
- Exercise bounds alone do not establish clinical plausibility or health.
- CSV output does not preserve every Pandas data type; specify ID types when reloading.
- Synthetic cleaned results must not be used for patient care.

