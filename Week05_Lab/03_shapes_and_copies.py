import numpy as np

original = np.array([10, 20, 30, 40, 50])

# C2. Protect the source
independent = original[1:4].copy()
independent[0]=888
print(original)

# C1. Observe shared memory
view = original[1:4]
view[0] = 999
print(original)

# C3. Transform shapes
values = np.arange(1, 13)
print(f"Original values:{values}")

matrix = values.reshape(3, 4) # Reshape into 3 rows and 4 columns
print(f"3 × 4 matrix:{matrix}")

transposed = matrix.T # Transpose: rows become columns
print(f"Transposed matrix:{transposed}")

flattened = matrix.flatten() # Flatten back into a one-dimensional array
print(f"Flattened array:{flattened}")
print()

# Create two 2 × 2 arrays
array_1 = np.array([
    [1, 2],
    [3, 4]
])

array_2 = np.array([
    [5, 6],
    [7, 8]
])

vertical = np.vstack((array_1, array_2))    # Combine vertically: add rows
print(f"Combined vertically: {vertical}")

horizontal = np.hstack((array_1, array_2))  # Combine horizontally: add columns
print(f"Combined horizontally: {horizontal}")

split_values = np.split(np.arange(12), 3)   # Split 12 values into three equal parts

print("Three equal parts:")
print(split_values[0])
print(split_values[1])
print(split_values[2])

