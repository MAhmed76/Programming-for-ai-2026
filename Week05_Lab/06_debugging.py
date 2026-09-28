import numpy as np

# F1. Incompatible shapes

a = np.ones((3, 4))
b = np.ones((3, 1))
result = a + b
print(result)

# F2. Array Boolean logic
values = np.array([10, 20, 30, 40])
selected = values[values > 15 and values < 35]

# F3. Wrong axis
scores = np.array([
    [70, 80, 90], 
    [60, 75, 85]])
student_averages = np.mean(scores, axis=1)
print(student_averages)



