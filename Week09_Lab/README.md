# Week 9 — Machine Fault Detection (Teaching Example)

## Dataset
Synthetic `data/machines_ml.csv`: 160 records; features: temp_c, vibration, runtime, pressure; target: `fault` (0=Normal, 1=Fault).

## Method
Stratified 75/25 train/test split (`random_state=42`). Depth-3 Decision Tree as an initial baseline; depth experiment uses 1, 2, 3, 5, None. The persisted model uses the selected depth 5. Fit only on training records.

## Baseline results (depth 3)
- Training accuracy: 89.17%
- Testing accuracy: 80.00%
- Confusion matrix, actual/predicted order [0,1]: [[25, 3], [5, 7]]
- TN=25, FP=3, FN=5, TP=7
- Selected saved-model depth: 5; observed test accuracy: 82.50%.
- See `reports/model_comparison.csv` for the depth experiment.

## Files
- `ml_pipeline.py`: standalone implementation
- `models/machine_predictor.joblib`: trusted model bundle with feature order
- `reports/model_comparison.csv`: tree-depth results