import json
from pathlib import Path

class Experiment:
    def __init__(self, experiment_id, model_name, dataset_name, accuracy):
        if not 0 <= accuracy <= 1:
            raise ValueError("Accuracy must be between 0 and 1.")
        self.experiment_id = experiment_id
        self.model_name = model_name
        self.dataset_name = dataset_name
        self.accuracy = accuracy

    def to_dictionary(self):
        return {
            "experiment_id": self.experiment_id,
            "model_name": self.model_name,
            "dataset_name": self.dataset_name,
            "accuracy": self.accuracy,
        }


def to_dictionary(self):
        """Convert the Experiment object into a dictionary."""
        return {
            "experiment_id": self.experiment_id,
            "model_name": self.model_name,
            "dataset_name": self.dataset_name,
            "accuracy": self.accuracy
        }


def save_experiments(experiments, file_path):
    """Save Experiment objects to a JSON file."""
    json_path = Path(file_path)

    # Create the data folder if it does not exist.
    json_path.parent.mkdir(parents=True, exist_ok=True)

    experiment_records = []

    for experiment in experiments:
        experiment_records.append(experiment.to_dictionary())

    with json_path.open("w", encoding="utf-8") as file:
        json.dump(experiment_records, file, indent=4)


def load_experiments(file_path):
    """Load and return experiment dictionaries from a JSON file."""
    json_path = Path(file_path)

    with json_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def main():
    lab_folder = Path(__file__).resolve().parent
    json_path = lab_folder / "data" / "experiments.json"

    try:
        experiments = [
            Experiment(
                "EXP-001",
                "Logistic Regression",
                "Student Performance",
                0.84
            ),
            Experiment(
                "EXP-002",
                "Decision Tree",
                "Student Performance",
                0.88
            ),
            Experiment(
                "EXP-003",
                "k-Nearest Neighbours",
                "Student Performance",
                0.91
            )
        ]

        save_experiments(experiments, json_path)

    except ValueError as error:
        print(f"Invalid experiment data: {error}")
        return

    except PermissionError:
        print(f"Cannot write to: {json_path}")
        print("Check that the data folder is writable.")
        return

    try:
        loaded_experiments = load_experiments(json_path)

    except FileNotFoundError:
        print(f"Experiment file was not found: {json_path}")
        print("The file belongs inside the Week04_Lab/data folder.")
        return

    except json.JSONDecodeError:
        print(f"The JSON data in {json_path} is invalid.")
        return

    best_experiment = max(
        loaded_experiments,
        key=lambda experiment: experiment["accuracy"]
    )

    print("Best experiment:", best_experiment)


if __name__ == "__main__":
    main()