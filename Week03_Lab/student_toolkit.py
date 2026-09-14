from student_utils import calculate_grade, calculate_average


def parse_marks(text):
    """Convert comma-separated text into a validated list of marks."""
    if not text.strip():
        raise ValueError("Enter at least one mark.")

    parts = text.split(",")
    marks = []

    for part in parts:
        cleaned_part = part.strip()

        if not cleaned_part:
            raise ValueError("A mark is missing between commas.")

        try:
            mark = float(cleaned_part)
        except ValueError:
            raise ValueError(f"'{cleaned_part}' is not a valid numeric mark.")

        if mark < 0 or mark > 100:
            raise ValueError("Every mark must be between 0 and 100.")

        marks.append(mark)

    return marks


def generate_summary(name, marks):
    """Generate a summary report for a student."""
    average = calculate_average(marks)
    grade = calculate_grade(average)
    return (
        f"Student Name: {name}\n"
        f"Marks: {marks}\n"
        f"Average Marks: {average:.2f}\n"
        f"Grade: {grade}"
    )


def save_report(filename, report):
    """Save the generated summary to a text file."""
    with open(filename, "w", encoding="utf-8") as file:
        file.write(report)
