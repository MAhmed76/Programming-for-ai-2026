def average(a, b):
    return (a + b) / 2

def double(number):
    return number * 2

try:
    age = int(input("Age: "))
except ValueError:
    print("Invalid input. Please enter a valid age.")


