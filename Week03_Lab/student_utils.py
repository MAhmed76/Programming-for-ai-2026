def calculate_grade(marks):
    if marks >= 85:
        return "A"
    elif marks >= 70:
        return "B"
    elif marks >= 60:
        return "C"
    elif marks >= 50:
        return "D"
    else:
        return "F"

def calculate_average(marks):
    return sum(marks) / len(marks)

#def calculate_average(*marks):
#    return sum(marks) / len(marks)

def format_summary(name, average, grade):
    return f"{name} has an average of {average:.2f} and a grade of {grade}"

#def format_summary(**details):
#    return f"{details['name']} has an average of {details['average']:.2f} and a grade of {details['grade']}"