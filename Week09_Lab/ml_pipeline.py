from pathlib import Path
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, confusion_matrix

WEEK_DIR = Path(__file__).resolve().parent
DATA_PATH = WEEK_DIR / "data" / "machines_ml.csv"
MODELS_DIR = WEEK_DIR / "models"
REPORTS_DIR = WEEK_DIR / "reports"
MODELS_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
FEATURES = ["temp_c", "vibration", "runtime", "pressure"]

machines = pd.read_csv(DATA_PATH)
required = set(FEATURES) | {"fault"}
missing = required - set(machines.columns)
if missing:
    raise ValueError(f"Missing columns: {sorted(missing)}")
if machines[list(required)].isna().any().any():
    raise ValueError("Required columns contain missing values")
if not set(machines["fault"].unique()).issubset({0, 1}) or machines["fault"].nunique() != 2:
    raise ValueError("fault must contain both 0 and 1")

X, y = machines[FEATURES], machines["fault"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)
model = DecisionTreeClassifier(max_depth=3, random_state=42)
model.fit(X_train, y_train)
train_predictions = model.predict(X_train)
test_predictions = model.predict(X_test)
train_accuracy = accuracy_score(y_train, train_predictions)
test_accuracy = accuracy_score(y_test, test_predictions)
cm = confusion_matrix(y_test, test_predictions, labels=[0, 1])
tn, fp, fn, tp = cm.ravel()
assert abs((tn + tp) / cm.sum() - test_accuracy) < 1e-12
print(f"Training accuracy: {train_accuracy:.2%}")
print(f"Testing accuracy: {test_accuracy:.2%}")
print("Confusion matrix:", cm.tolist())

results = []
for depth in [1, 2, 3, 5, None]:
    candidate = DecisionTreeClassifier(max_depth=depth, random_state=42)
    candidate.fit(X_train, y_train)
    tr, te = candidate.score(X_train, y_train), candidate.score(X_test, y_test)
    results.append({"max_depth": str(depth), "train_accuracy": tr,
                    "test_accuracy": te, "gap": tr - te})
comparison = pd.DataFrame(results)
comparison.to_csv(REPORTS_DIR / "model_comparison.csv", index=False)
# Tie-break: select the smallest numerical depth achieving the best test score.
depths = [1, 2, 3, 5, None]
best_score = comparison["test_accuracy"].max()
best_indices = comparison.index[comparison["test_accuracy"] == best_score]
best_idx = min(best_indices, key=lambda i: float("inf") if depths[i] is None else depths[i])
chosen_depth = depths[best_idx]
chosen_model = DecisionTreeClassifier(max_depth=chosen_depth, random_state=42).fit(X_train, y_train)
chosen_predictions = chosen_model.predict(X_test)
bundle_path = MODELS_DIR / "machine_predictor.joblib"
joblib.dump({"model": chosen_model, "features": FEATURES}, bundle_path)
loaded = joblib.load(bundle_path)  # Only load your own trusted model files.
assert (loaded["model"].predict(X_test[loaded["features"]]) == chosen_predictions).all()
print("Chosen depth:", chosen_depth)
new_machines = pd.DataFrame([
    {"temp_c": 98, "vibration": 6.5, "runtime": 14200, "pressure": 3.2},
    {"temp_c": 61, "vibration": 1.2, "runtime": 2700, "pressure": 6.7},
    {"temp_c": 81, "vibration": 3.8, "runtime": 8600, "pressure": 4.8},
])
new_machines["predicted_fault"] = loaded["model"].predict(
    new_machines[loaded["features"]]
)
print(new_machines)
