# 02_student_summary.py
import student_utils

name = "Ahmed"
marks = [78, 86, 91]
average = student_utils.calculate_average(marks)
#average = student_utils.calculate_average(78, 86, 91)
grade = student_utils.calculate_grade(average)
summary = student_utils.format_summary(name, average, grade)
#summary = student_utils.format_summary(name=name, average=average, grade=grade)
print(summary)
