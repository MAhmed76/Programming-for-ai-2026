# Week 10 — Spambase Classifier Comparison

## Source and curation
UCI Spambase: https://archive.ics.uci.edu/dataset/94/spambase
Hopkins, M., Reeber, E., Forman, G., & Suermondt, J. (1999). Spambase [Dataset].
UCI Machine Learning Repository. https://doi.org/10.24432/C53G6X (CC BY 4.0).
Raw data: 4601 rows, 57 features and one target; no missing values.
Removed 391 exact duplicates; excluded 6 feature-identical
rows with opposite labels. Usable rows: 4204. Do not interpret conflicts as proven annotation errors.
Target: 0=legitimate, 1=spam. Inputs: 48 word frequencies, 6 character frequencies,
3 capital-run statistics. Feature ranges: reports/feature_ranges.csv.

## Validation protocol
Stratified 75/25 development/test split, random_state=42.
Development: 3153 rows; test: 1051 rows.
Five StratifiedKFold folds, shuffle=True, random_state=42; identical folds for all candidates.
Tree depth=4; scaled kNN k=5; scaled Logistic Regression max_iter=2000;
Gaussian NB; most-frequent dummy baseline. Spam is the positive class.
Highest unrounded mean validation F1 wins; exact ties resolved alphabetically by model name.
CV score spread uses sample SD (ddof=1), not a confidence interval.

## Validation results (unrounded)
              model  accuracy  accuracy_std  precision  precision_std   recall  recall_std       f1   f1_std
Logistic Regression  0.922929      0.006814   0.919976       0.016657 0.883846    0.009573 0.901447 0.008156
      Decision Tree  0.892802      0.015462   0.912219       0.039287 0.810653    0.009354 0.858035 0.016965
               k-NN  0.890253      0.022454   0.886437       0.031530 0.831310    0.028198 0.857946 0.029022
        Gaussian NB  0.826201      0.019845   0.711716       0.025901 0.950670    0.012812 0.813758 0.017141
  Majority baseline  0.601332      0.000688   0.000000       0.000000 0.000000    0.000000 0.000000 0.000000

## Selected model and final test results
Selected by CV: Logistic Regression
              model  accuracy  precision   recall       f1
Logistic Regression  0.923882   0.908434 0.899761 0.904077
Confusion matrix [[TN, FP], [FN, TP]]: [[594, 38], [42, 377]]
False positives: 38 legitimate emails flagged; false negatives: 42 spam emails missed.
Refitted on all development rows; test result did not change model/settings.
Saved bundle: models/spam_predictor.joblib; reload predictions verified equal.

## Limitations and responsible use
Historical 1999 corpus; vocabulary and class prevalence can change.
Corpus-specific indicators may not transfer. Curation excludes ambiguous feature patterns
and changes the evaluated population. This is an educational benchmark, not a deployment-ready filter.
Operational error costs, thresholds and monitoring require separate development work.
Load joblib files only from trusted sources and retain compatible environment versions.

## Environment
Python 3.14.3; scikit-learn 1.9.1;
pandas 3.0.6; NumPy 2.5.3; joblib 1.6.0.
