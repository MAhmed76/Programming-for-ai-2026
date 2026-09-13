def read_age():
    try:
        age = int(input("Enter your age: "))
        return age
    except ValueError as e:
        print(f"Invalid input: {e}. Please enter a valid age.")


def safe_divide():
    try:
        numerator = float(input("Enter numerator: "))
        denominator = float(input("Enter denominator: "))
        return numerator / denominator
    except ValueError as e:
        print(f"Invalid input: {e}. Please enter valid numbers.")
    except ZeroDivisionError as e:
        print(f"Error: {e}. Cannot divide by zero.")
