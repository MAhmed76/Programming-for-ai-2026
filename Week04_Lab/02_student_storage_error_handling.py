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
    lab_folder = Path(__file__).resolve().parent
    csv_path = lab_folder / "data" / "students.csv"
    reports_folder = lab_folder / "reports"

    try:
        students = load_students(csv_path)

    except FileNotFoundError:
        print(f"Student data file was not found: {csv_path}")
        print("Place students.csv inside the Week04_Lab/data folder.")
        return

    except ValueError as error:
        print(f"Invalid student data: {error}")
        return

    for student in students:
        print(student.format_profile())
        print()

        report_path = reports_folder / f"{student.sap_id}.txt"

        try:
            save_student_report(student, report_path)

        except PermissionError:
            print(f"Cannot write the report to: {report_path}")
            print("Check that the folder is writable.")
            return

    class_average = sum(
        student.calculate_average() for student in students
    ) / len(students)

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
