import numpy as np

# D1. Vectorized transformations
temperatures = np.array([20, 25, 30, 35, 40])
fahrenheit = temperatures * 9 / 5 + 32

marks = np.array([55, 67, 72, 88, 91])
adjusted = np.minimum(marks + 5, 100)

normalized = (marks - marks.min()) / (marks.max() - marks.min())

print(np.round(normalized, 2))
# Normalization changes values from their original scale to a common scale, usually from 0 to 1, while preserving their relative positions.

age = np.array([20, 40, 60])
income = np.array([30000, 150000, 300000])

print(f"age: {age}")
print(f"income: {income}")

# After Normalization
normalized_age = (age - age.min()) /  (age.max() - age.min())
normalized_income = (income - income.min()) /  (income.max() - income.min())


print(np.round(normalized_age, 2))
print(np.round(normalized_income, 2))

# Normalization places different numerical features on a common scale. 
# This prevents a feature with naturally large numbers from dominating a model only because of its measurement scale


# D2. Broadcast a bonus

scores = np.array([[70, 75, 80], [60, 65, 70], [85, 90, 95]])
bonus = np.array([2, 3, 5])
adjusted_scores = scores + bonus
print(adjusted_scores)

# D3. Center features


