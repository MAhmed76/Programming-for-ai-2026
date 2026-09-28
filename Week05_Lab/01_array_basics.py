import numpy as np

marks = np.array([78, 85, 91, 66, 88])
matrix = np.arange(12).reshape(3, 4)
images = np.zeros((2, 4, 4))
identity = np.eye(4)
values = np.linspace(0, 1, 10)

print("Marks:")
print(marks)
print("Shape:", marks.shape)
print("Dimensions:", marks.ndim)
print("Size:", marks.size)
print("Data type:", marks.dtype)

print("\nMatrix:")
print(matrix)
print("Shape:", matrix.shape)
print("Dimensions:", matrix.ndim)
print("Size:", matrix.size)
print("Data type:", matrix.dtype)

print("\nImages:")
print(images)
print("Shape:", images.shape)
print("Dimensions:", images.ndim)
print("Size:", images.size)
print("Data type:", images.dtype)

print("\nIdentity matrix:")
print(identity)
print("Shape:", identity.shape)
print("Dimensions:", identity.ndim)
print("Size:", identity.size)
print("Data type:", identity.dtype)

print("\nEvenly spaced values:")
print(values)
print("Shape:", values.shape)
print("Dimensions:", values.ndim)
print("Size:", values.size)
print("Data type:", values.dtype)

# marks.shape is (5,) because it is a one-dimensional vector containing five elements.
# matrix.shape is (3, 4) because it is a two-dimensional array containing three rows and four columns.