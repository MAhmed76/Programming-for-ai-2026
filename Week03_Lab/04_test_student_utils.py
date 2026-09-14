from student_toolkit import parse_marks
from student_utils import calculate_average, calculate_grade

# Grade boundary tests
assert calculate_grade(85) == "A"
assert calculate_grade(84) == "B"
assert calculate_grade(70) == "B"
assert calculate_grade(60) == "C"
assert calculate_grade(50) == "D"
assert calculate_grade(49) == "F"

assert calculate_average([60, 70, 80]) == 70

# Average test
assert round(calculate_average([78, 65, 92]), 2) == 78.33

# Parsing tests
assert parse_marks("78,65,92") == [78.0, 65.0, 92.0]
assert parse_marks("78, 65, 92") == [78.0, 65.0, 92.0]
assert parse_marks("0,50,85,100") == [0.0, 50.0, 85.0, 100.0]


print("All assertion checks passed.")