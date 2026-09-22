import json
from pathlib import Path

from experiment import Experiment


def add_experiment(experiments, experiment_id, model_name, dataset_name, accuracy):
    """Create, validate, and add an experiment."""
    accuracy = float(accuracy)

    experiment = Experiment(experiment_id, model_name, dataset_name, accuracy)

    experiments.append(experiment)
    return experiment


def display_experiments(experiments):
    """Display all experiments clearly."""
    if not experiments:
        print("No experiments are available.")
        return

    for experiment in experiments:
        print(f"{experiment.experiment_id} | {experiment.model_name} | {experiment.dataset_name} | Accuracy: {experiment.accuracy:.2f}")


def search_experiment(experiments, experiment_id):
    """Return an experiment with the given ID."""
    for experiment in experiments:
        if experiment.experiment_id == experiment_id:
            return experiment

    return None


def find_best_experiment(experiments):
    """Return the experiment with the highest accuracy."""
    if not experiments:
        return None

    return max(experiments, key=lambda experiment: experiment.accuracy) # Key tells the Python, which value should I use to compare the items?


def save_experiments(experiments, file_path):
    """Save experiments to a JSON file."""
    json_path = Path(file_path) # convetrs "Week04_Lab/data/experiments.json" into Python Object
    json_path.parent.mkdir(parents=True, exist_ok=True) # Ensure that the folder for the JSON file exists before attempting to write the file. Do not raise an error if the directory already exists.

    records = [ experiment.to_dictionary() for experiment in experiments ] # This conversion is necessary because json.dump() cannot directly save custom Experiment objects. Dictionaries, lists, strings, numbers, booleans, and None are JSON-compatible.

    with json_path.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)


def load_experiments(file_path):
    """Load experiments from JSON."""
    json_path = Path(file_path)

    if not json_path.exists():
        return []

    try:
        with json_path.open("r", encoding="utf-8") as file:
            records = json.load(file)

    except json.JSONDecodeError:
        print("The experiment JSON data is invalid.")
        return []

    experiments = []

    for record in records: # records contains dictionaries loaded from JSON.
        experiment = Experiment(record["experiment_id"], record["model_name"], record["dataset_name"], record["accuracy"])
        experiments.append(experiment) # experiments contains Experiment objects.

    return experiments


def write_summary(experiments, file_path):
    """Write a text summary of all experiments."""
    report_path = Path(file_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    best = find_best_experiment(experiments)

    lines = ["EXPERIMENT SUMMARY", ""]

    for experiment in experiments:
        lines.append(f"{experiment.experiment_id}: {experiment.model_name}, accuracy {experiment.accuracy:.2f}") # adds one item.

    if best is not None:
        lines.extend(["", f"Best experiment: {best.experiment_id}, Model: {best.model_name}, Accuracy: {best.accuracy:.2f}"]) # append() adds one item, while extend() adds multiple items.
                      
    with report_path.open("w", encoding="utf-8") as file:
        file.write("\n".join(lines))


def run_assertions():
    """Run checks for the tracker logic."""
    test_experiments = []

    first = add_experiment(test_experiments, "TEST-1", "Decision Tree", "Test Data", "0.80")

    second = add_experiment(test_experiments, "TEST-2", "kNN", "Test Data", 0.90)

    # Validation and numeric conversion
    assert first.accuracy == 0.80

    # Dictionary conversion
    assert first.to_dictionary()["model_name"] == "Decision Tree"

    # Successful search
    assert search_experiment(test_experiments, "TEST-2") is second

    # Unsuccessful search
    assert search_experiment(test_experiments, "TEST-9") is None

    # Comparison
    assert find_best_experiment(test_experiments) is second

    # Invalid accuracy
    try:
        add_experiment( test_experiments, "TEST-3", "Invalid Model", "Test Data", 1.5)
        assert False
    except ValueError:
        pass

    print("All assertions passed.")


def main():
    """Run a complete experiment-tracker demonstration."""
    # Python automatically finds the folder containing the running script.
    lab_folder = Path(__file__).resolve().parent  # __file__ contains the path of the current Python file (D:\Teaching\courses\Programming-for-AI-2026\Week04_Lab\05_experiment_tracker.py)
    json_path = lab_folder / "data" / "experiments.json"
    report_path = lab_folder / "reports" / "experiment_summary.txt"

    run_assertions()

    # Load existing data at startup.
    experiments = load_experiments(json_path)
    print(f"\nLoaded at startup: {len(experiments)} records")

    # Add demonstration records only when the file is empty.
    if not experiments:
        try:
            add_experiment(experiments, "EXP-001", "Logistic Regression", "Student Performance", "0.84")
            add_experiment(experiments, "EXP-002", "Decision Tree", "Student Performance", "0.88")
            add_experiment(experiments, "EXP-003", "kNN", "Student Performance", "0.91")

        except ValueError as error:
            print(f"Invalid experiment data: {error}")
            return

    print("\nAll experiments:")
    display_experiments(experiments)

    found = search_experiment(experiments, "EXP-002")

    print("\nSearch result:")

    if found is not None:
        print(found.to_dictionary())
    else:
        print("Experiment was not found.")

    best = find_best_experiment(experiments)

    print("\nBest experiment:")

    if best is not None:
        print(f"{best.experiment_id} | {best.model_name} | Accuracy: {best.accuracy:.2f}")

    try:
        save_experiments(experiments, json_path)
        write_summary(experiments, report_path)

    except PermissionError:
        print("The selected file location is not writable.")
        return

    # Simulate restarting by loading the saved file again.
    reloaded_experiments = load_experiments(json_path)

    print("\nReload test:")
    print(f"Successfully reloaded {len(reloaded_experiments)} records.")

    assert len(reloaded_experiments) == len(experiments)
    print("Reload assertion passed.")


if __name__ == "__main__":
    main()
