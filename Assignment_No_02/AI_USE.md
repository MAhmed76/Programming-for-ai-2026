# AI use — instructor reference solution

This package was generated with OpenAI Codex in response to the instructor's
request. It is an instructor reference, not a student's declaration of original work.
Students should document their own actual prompts, decisions, and verification.

## Relevant requests

1. Request: adapt Assignment 2 from student records to patient records while
   keeping almost the same tasks and format.
   Result: PatientDataset specification, synthetic 100-record CSV, field-specific
   ranges, department mappings, and revised expected results.
2. Request: “Now provide its complete solution package.”
   Result: class implementation, demo, tests, documentation, and generated exports.

## Review and verification

The implementation uses separate allowed ranges for age and heart rate instead
of carrying over the student assignment's 0–100 percentage rule. It computes
medians after exact deduplication and removal of invalid values, and preserves
flags for all substitutions.

No rejected AI suggestion is claimed here. Additional failure cases check missing
IDs, conflicting IDs after trimming, no valid values for either median, missing
input files, and absent required columns. Tests also verify inclusive boundaries,
independent copies, unchanged original data, and JSON round-trip equality.

The supplied-data demo and all 12 assertion-based test groups were run successfully.

