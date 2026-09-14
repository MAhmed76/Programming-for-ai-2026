def average(a, b):
    return (a + b) / 2

def double(number):
    return number * 2

try:
    age = int(input("Age: "))
except ValueError:
    print("Invalid input. Please enter a valid age.")


def calculate_grade(mark):
    if mark >= 85:
        return "A"
    elif mark >= 70:
        return "B"
    else:
        return "below B"

ali_mark = 88
print(f"Ali: {calculate_grade(ali_mark)}")
print("Ali: below B")

sara_mark = 73
print(f"Sara: {calculate_grade(sara_mark)}")
print("Sara: below B")

hamza_mark = 62 
print(f"Hamza: {calculate_grade(hamza_mark)}")
print("Hamza: below B")

