import csv
from pathlib import Path
from student import Student


def load_students(file_path):
    students = []

    with Path(file_path).open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        type(reader)

        for row in reader:
            marks = [float(row["mark1"]), float(row["mark2"]), float(row["mark3"])]

            student = Student(row["sap_id"], row["name"], marks)

            students.append(student)
    return students


def save_student_report(student, file_path):
    """Save a student's report to a UTF-8 text file."""
    report_path = Path(
        file_path
    )  # Path creates a path object with built-in file and folder operations.

    # Create the reports folder if it does not exist.
    report_path.parent.mkdir(parents=True, exist_ok=True)

    report = (
        f"SAP ID: {student.sap_id}\n"
        f"Name: {student.name}\n"
        f"Average: {student.calculate_average():.2f}\n"
        f"Grade: {student.calculate_grade()}\n"
    )

    with report_path.open("w", encoding="utf-8") as file:
        file.write(report)


def main():
    """Load students, display profiles, and save reports."""
    csv_path = Path("week04_Lab/data/students.csv")
    reports_folder = Path("week04_Lab/reports")

    students = load_students(csv_path)

    # Display each student's profile and save their report.
    for student in students:
        print(student.format_profile())
        print()

        report_path = reports_folder / f"{student.sap_id}.txt"
        save_student_report(student, report_path)

    # Calculate the overall class average.
    total = 0

    for student in students:
        total += student.calculate_average()

    class_average = total / len(students)
    print(f"Class average: {class_average:.2f}")

    # Open and display every generated report.
    print("\nGenerated reports:")

    for student in students:
        report_path = reports_folder / f"{student.sap_id}.txt"

        with report_path.open("r", encoding="utf-8") as file:
            print(f"\n--- {report_path.name} ---")
            print(file.read())


if __name__ == "__main__":
    main()
