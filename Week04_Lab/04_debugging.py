import csv
import json


# F1. Missing self


# Error: self is missing from the constructor parameters.
# Cause: Python passes the newly created object as the first argument.
# Fix: Add self as the first parameter.
class Student:
    def __init__(self, name, marks):
        self.name = name
        self.marks = marks


# F2. Wrong file mode


def write_csv_row():
    """Write a student row to a CSV file."""

    # Error: The file was opened using read mode, "r".
    # Cause: csv.writer() cannot write to a read-only file.
    # Fix: Use append mode, "a", to add a new row.
    with open("students.csv", "a", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Ali", 85])


# F3. Raw object in JSON


class Model:
    def __init__(self, name, accuracy):
        self.name = name
        self.accuracy = accuracy

    def to_dictionary(self):
        return {"name": self.name, "accuracy": self.accuracy}


def save_model(model):
    """Save a model as JSON-compatible data."""

    # Error: json.dump(model, file) receives a custom Python object.
    # Cause: JSON cannot directly serialize arbitrary class objects.
    # Fix: Convert the object to a dictionary before saving it.
    with open("model.json", "w", encoding="utf-8") as file:
        json.dump(model.to_dictionary(), file, indent=4)


def main():
    student = Student("Ahmed", [78, 86, 91])
    print("Student:", student.name, student.marks)

    write_csv_row()
    print("CSV row written successfully.")

    model = Model("Spam Classifier", 0.91)
    save_model(model)
    print("Model saved successfully.")


if __name__ == "__main__":
    main()
