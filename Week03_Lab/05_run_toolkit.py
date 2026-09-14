from student_toolkit import generate_summary, parse_marks, save_report

def main():
    """Run the student analytics application."""

    name = input("Enter your name: ")
    marks_input = input("Enter marks separated by commas: ")

    try:
        marks = parse_marks(marks_input)
    except ValueError as e:
        print("Invalid marks:", e)

    else:
        report = generate_summary(name, marks)
        print(report)

        save_report("student_report.txt", report)

if __name__ == "__main__":
    main()