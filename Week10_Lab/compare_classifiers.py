from pathlib import Path
from io import BytesIO
from urllib.request import urlretrieve
from zipfile import ZipFile
import numpy as np
import pandas as pd

RANDOM_STATE = 42
# Support a notebook opened from either the course root or week10 itself.
working_dir = Path.cwd()
LAB_DIR = Path.cwd()  # Use Week10_Lab directly as the lab folder.
DATA_DIR = LAB_DIR / "data"
REPORTS_DIR = LAB_DIR / "reports"
FIGURES_DIR = LAB_DIR / "figures"
MODELS_DIR = LAB_DIR / "models"
for folder in [DATA_DIR, REPORTS_DIR, FIGURES_DIR, MODELS_DIR]:
    folder.mkdir(parents=True, exist_ok=True)


from IPython.display import display
import sklearn
import joblib
import sys
print("Python:", sys.version.split()[0])
print("scikit-learn:", sklearn.__version__)
print("Lab folder:", LAB_DIR.resolve())

archive_path = DATA_DIR / "spambase.zip"
if not archive_path.exists():
    urlretrieve(
        "https://archive.ics.uci.edu/static/public/94/spambase.zip",
        archive_path,
    )
with ZipFile(archive_path) as archive:
    names_text = archive.read("spambase.names").decode("utf-8")
    FEATURES = [line.split(":")[0] for line in names_text.splitlines()
                if line.startswith(("word_freq_", "char_freq_",
                                    "capital_run_length_"))]
    data = pd.read_csv(BytesIO(archive.read("spambase.data")), header=None)
data.columns = FEATURES + ["is_spam"]
print("Loaded:", data.shape)
display(data.head())

assert len(FEATURES) == 57 and data.shape[1] == 58
assert all(pd.api.types.is_numeric_dtype(data[c]) for c in data)
assert np.isfinite(data.to_numpy()).all(), "Missing or infinite value"
assert set(data["is_spam"].unique()) == {0, 1}
print("Raw shape:", data.shape)
print("Missing values:", int(data.isna().sum().sum()))
print("Raw class counts:", data["is_spam"].value_counts().to_dict())

# Fixed classroom curation rule, applied before any model comparison.
exact_duplicates = int(data.duplicated().sum())
clean = data.drop_duplicates().copy()
# Feature-identical rows now have opposite labels; exclude both.
ambiguous = clean.duplicated(subset=FEATURES, keep=False)
print("Exact duplicate rows removed:", exact_duplicates)
print("Ambiguous feature rows excluded:", int(ambiguous.sum()))
clean = clean.loc[~ambiguous].reset_index(drop=True)
X = clean[FEATURES].copy()
y = clean["is_spam"].astype(int)  # 0 = legitimate, 1 = spam
print("Usable feature matrix:", X.shape)
print("Class counts:", y.value_counts().sort_index().to_dict())
print("Class proportions:", y.value_counts(normalize=True).round(3))
print(X.describe().T.round(2).to_string())

assert data.shape == (4601, 58)
assert exact_duplicates == 391 and int(ambiguous.sum()) == 6
assert X.shape == (4204, 57)
assert y.value_counts().to_dict() == {0: 2528, 1: 1676}
for label, name in {0: "Legitimate", 1: "Spam"}.items():
    count = int((y == label).sum())
    print(f"{name}: {count} / {len(y)} = {count / len(y):.2%}")
frequency_features = [c for c in FEATURES if c.startswith(("word_freq_", "char_freq_"))]
capital_features = [c for c in FEATURES if c.startswith("capital_run_length_")]
assert X[frequency_features].ge(0).all().all()
assert X[frequency_features].le(100).all().all()
assert X[capital_features].ge(0).all().all()
print("Frequency values fall within 0–100%; capital-run statistics are nonnegative.")
range_summary = X.agg(["min", "max"]).T
range_summary.to_csv(REPORTS_DIR / "feature_ranges.csv")
display(range_summary.loc[["word_freq_free", "char_freq_!", *capital_features]])

from sklearn.model_selection import train_test_split

X_dev, X_test, y_dev, y_test = train_test_split(
    X, y, test_size=0.25, random_state=RANDOM_STATE, stratify=y
)
assert set(X_dev.index).isdisjoint(X_test.index)
assert not X.duplicated().any()  # No identical feature rows cross the split.
print("Development:", X_dev.shape, y_dev.value_counts().to_dict())
print("Final test:", X_test.shape, y_test.value_counts().to_dict())

assert len(X_dev) == 3153 and len(X_test) == 1051
for title, labels in [("All usable data", y), ("Development", y_dev), ("Reserved test", y_test)]:
    print(title)
    for label, name in {0: "Legitimate", 1: "Spam"}.items():
        print(f"  {name}: {(labels == label).sum()} ({(labels == label).mean():.2%})")
print("Development/test index overlap:", len(set(X_dev.index) & set(X_test.index)))

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.dummy import DummyClassifier

models = {
    "Decision Tree": DecisionTreeClassifier(
        max_depth=4, random_state=RANDOM_STATE),
    "k-NN": make_pipeline(
        StandardScaler(), KNeighborsClassifier(n_neighbors=5)),
    "Logistic Regression": make_pipeline(
        StandardScaler(), LogisticRegression(max_iter=2000)),
    "Gaussian NB": GaussianNB(),
    "Majority baseline": DummyClassifier(strategy="most_frequent"),
}
print("Candidates:", list(models))
display(models["Logistic Regression"])

from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score, make_scorer
)

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
folds = list(cv.split(X_dev, y_dev))  # Reuse identical folds for all models.
scoring = {
    "accuracy": "accuracy",
    "precision": make_scorer(precision_score, zero_division=0),
    "recall": make_scorer(recall_score, zero_division=0),
    "f1": make_scorer(f1_score, zero_division=0),
}  # Binary metrics treat class 1 (spam) as positive.

for number, (train_idx, valid_idx) in enumerate(folds, start=1):
    assert set(train_idx).isdisjoint(valid_idx)
    print(f"Fold {number}: training={len(train_idx)}, validation={len(valid_idx)}, "
          f"spam in validation={int(y_dev.iloc[valid_idx].sum())}")
assert sorted(np.concatenate([valid for _, valid in folds]).tolist()) == list(range(len(X_dev)))

results = []
cv_details = {}
for name, candidate in models.items():
    scores = cross_validate(
        candidate, X_dev, y_dev, cv=folds, scoring=scoring
    )
    cv_details[name] = scores
    row = {"model": name}
    for metric in scoring:
        # sklearn calls each validation fold "test"; this is NOT X_test.
        values = scores[f"test_{metric}"]
        row[metric] = values.mean()
        row[f"{metric}_std"] = values.std(ddof=1)
    results.append(row)


print("Completed:", len(results), "candidates")

comparison = pd.DataFrame(results).sort_values(
    ["f1", "model"], ascending=[False, True]
).reset_index(drop=True)
print(comparison.round(3).to_string(index=False))
comparison.to_csv(REPORTS_DIR / "model_comparison.csv", index=False)

baseline = comparison.set_index("model").loc["Majority baseline"]
for metric in ["accuracy", "precision", "recall", "f1"]:
    leader = comparison.loc[comparison[metric].idxmax()]
    print(f"Highest mean {metric}: {leader['model']} ({leader[metric]:.4f})")
for _, row in comparison.iterrows():
    if row["model"] != "Majority baseline":
        print(f"{row['model']}: accuracy improvement over baseline = "
              f"{row['accuracy'] - baseline['accuracy']:+.4f}; "
              f"F1 improvement = {row['f1'] - baseline['f1']:+.4f}")
top_two = comparison.head(2)
print("Top-two mean F1 difference:", float(top_two.iloc[0]["f1"] - top_two.iloc[1]["f1"]))
display(top_two[["model", "precision", "recall", "f1", "f1_std"]].round(4))

import matplotlib.pyplot as plt

metrics = ["accuracy", "precision", "recall", "f1"]
ax = comparison.set_index("model")[metrics].plot(
    kind="bar", ylim=(0, 1), figsize=(10, 5)
)
ax.set_ylabel("Mean validation score")
ax.set_xlabel("Model")
ax.set_title("Spambase: five-fold cross-validation on development data")
plt.xticks(rotation=20, ha="right")
plt.tight_layout()
plt.savefig(FIGURES_DIR / "model_comparison.png", dpi=200)
display(ax.figure)
plt.close(ax.figure)

from sklearn.base import clone

# Predeclared rule: highest unrounded mean CV F1.
# An exact tie uses alphabetical model name for reproducibility.
selected_name = comparison.iloc[0]["model"]
selected_model = clone(models[selected_name])
selected_model.fit(X_dev, y_dev)  # Refit using ALL development rows.
test_predictions = selected_model.predict(X_test)
print("Selected using CV only:", selected_name)

final_metrics = pd.DataFrame([{
    "model": selected_name,
    "accuracy": accuracy_score(y_test, test_predictions),
    "precision": precision_score(y_test, test_predictions, zero_division=0),
    "recall": recall_score(y_test, test_predictions, zero_division=0),
    "f1": f1_score(y_test, test_predictions, zero_division=0),
}])
print(final_metrics.round(3).to_string(index=False))
final_metrics.to_csv(REPORTS_DIR / "final_test_metrics.csv", index=False)

from sklearn.metrics import confusion_matrix

cm = confusion_matrix(y_test, test_predictions, labels=[0, 1])
tn, fp, fn, tp = cm.ravel()
assert cm.sum() == len(y_test)
print("Rows = actual; columns = predicted; label order = [0, 1]")
print(cm)
print(f"TN={tn}, FP={fp}, FN={fn}, TP={tp}")
pd.DataFrame(cm, index=["actual_0", "actual_1"],
             columns=["pred_0", "pred_1"]).to_csv(
    REPORTS_DIR / "confusion_matrix.csv"
)

from sklearn.metrics import classification_report
print(classification_report(
    y_test, test_predictions, labels=[0, 1],
    target_names=["Legitimate", "Spam"], digits=3, zero_division=0
))
print(f"{fp} legitimate emails were flagged as spam; {fn} spam emails were missed.")
print(f"Hand check — accuracy: ({tn}+{tp})/{len(y_test)} = {(tn+tp)/len(y_test):.4f}")
print(f"Hand check — spam precision: {tp}/({tp}+{fp}) = {tp/(tp+fp) if tp+fp else 0:.4f}")
print(f"Hand check — spam recall: {tp}/({tp}+{fn}) = {tp/(tp+fn) if tp+fn else 0:.4f}")

import joblib
import sklearn

bundle_path = MODELS_DIR / "spam_predictor.joblib"
bundle = {
    "model": selected_model,  # Fitted pipeline, including its scaler if used.
    "features": FEATURES,
    "target_mapping": {0: "legitimate", 1: "spam"},
    "selected_name": selected_name,
    "sklearn_version": sklearn.__version__,
}
joblib.dump(bundle, bundle_path)
loaded = joblib.load(bundle_path)  # Only load a file that you trust.
reloaded_predictions = loaded["model"].predict(X_test[loaded["features"]])
assert np.array_equal(reloaded_predictions, test_predictions)
print("Saved and verified:", bundle_path)

new_email = X_test.iloc[[0]].copy()  # A 1-row DataFrame with all 57 features.
aligned = new_email[loaded["features"]]
prediction = int(loaded["model"].predict(aligned)[0])
print("Predicted:", loaded["target_mapping"][prediction])
print("Actual:", loaded["target_mapping"][int(y_test.iloc[0])])

debugging_text = """# Week 10 Debugging Record

| Case | Problem | Cause | Correction |
|---|---|---|---|
| E3 Leakage | Validation information influences preprocessing | Scaler fitted before CV on all development rows, or on the entire dataset | Put StandardScaler inside the pipeline; fit on each CV training fold only |
| E4 Unfair comparison | Scores use different evidence | Different partitions/folds for candidates, or test scores used for selection | Reuse the fixed development partition, fold indices and scoring; reserve test for the final choice |
| E5 Metric meaning | Precision/recall or errors interpreted for the wrong class | Incorrect positive-label assumption | Document 0=legitimate and 1=spam; FP flags legitimate mail, FN misses spam |
| E6 Schema mismatch | Missing or reordered input features | New data do not follow training column names/order | Validate required features, align to saved order, restore missing real data rather than inventing values |
"""
(REPORTS_DIR / "debugging.md").write_text(debugging_text, encoding="utf-8")
row = X_dev.iloc[[0]].copy()
reordered = row[row.columns[::-1]]
original_prediction = loaded["model"].predict(row[loaded["features"]])
aligned_prediction = loaded["model"].predict(reordered[loaded["features"]])
assert np.array_equal(original_prediction, aligned_prediction)
print("Reordered input: alignment preserves its prediction.")
missing_row = row.drop(columns=[FEATURES[0]])
missing_features = [c for c in loaded["features"] if c not in missing_row.columns]
print("Missing-feature check detects:", missing_features)
assert missing_features == [FEATURES[0]]
print("Saved:", REPORTS_DIR / "debugging.md")

readme = f"""# Week 10 — Spambase Classifier Comparison

## Source and curation
UCI Spambase: https://archive.ics.uci.edu/dataset/94/spambase
Hopkins, M., Reeber, E., Forman, G., & Suermondt, J. (1999). Spambase [Dataset].
UCI Machine Learning Repository. https://doi.org/10.24432/C53G6X (CC BY 4.0).
Raw data: {data.shape[0]} rows, 57 features and one target; no missing values.
Removed {exact_duplicates} exact duplicates; excluded {int(ambiguous.sum())} feature-identical
rows with opposite labels. Usable rows: {len(X)}. Do not interpret conflicts as proven annotation errors.
Target: 0=legitimate, 1=spam. Inputs: 48 word frequencies, 6 character frequencies,
3 capital-run statistics. Feature ranges: reports/feature_ranges.csv.

## Validation protocol
Stratified 75/25 development/test split, random_state=42.
Development: {len(X_dev)} rows; test: {len(X_test)} rows.
Five StratifiedKFold folds, shuffle=True, random_state=42; identical folds for all candidates.
Tree depth=4; scaled kNN k=5; scaled Logistic Regression max_iter=2000;
Gaussian NB; most-frequent dummy baseline. Spam is the positive class.
Highest unrounded mean validation F1 wins; exact ties resolved alphabetically by model name.
CV score spread uses sample SD (ddof=1), not a confidence interval.

## Validation results (unrounded)
{comparison.to_string(index=False)}

## Selected model and final test results
Selected by CV: {selected_name}
{final_metrics.to_string(index=False)}
Confusion matrix [[TN, FP], [FN, TP]]: {cm.tolist()}
False positives: {fp} legitimate emails flagged; false negatives: {fn} spam emails missed.
Refitted on all development rows; test result did not change model/settings.
Saved bundle: models/spam_predictor.joblib; reload predictions verified equal.

## Limitations and responsible use
Historical 1999 corpus; vocabulary and class prevalence can change.
Corpus-specific indicators may not transfer. Curation excludes ambiguous feature patterns
and changes the evaluated population. This is an educational benchmark, not a deployment-ready filter.
Operational error costs, thresholds and monitoring require separate development work.
Load joblib files only from trusted sources and retain compatible environment versions.

## Environment
Python {sys.version.split()[0]}; scikit-learn {sklearn.__version__};
pandas {pd.__version__}; NumPy {np.__version__}; joblib {joblib.__version__}.
"""
(LAB_DIR / "README.md").write_text(readme, encoding="utf-8")
print("Saved:", LAB_DIR / "README.md")
