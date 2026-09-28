import numpy as np

data = np.array([
    [10, 20, 30, 40],
    [50, 60, 70, 80],
    [90, 100, 110, 120],
    [130, 140, 150, 160],
])


print(f"First Row: {data[0,:]}")
print(f"Last Column: {data[:,3]}")
print(f"Last Column: {data[:,-1]}") # -1 means the last column. It continues to work if the number of columns changes.
print(f"Middle 2 × 2 block:{data[1:3,1:3]}") # index 3 is excluded
print(f"Every second row:{data[::2]}") # data[start:stop:step] ; Start from the beginning. Continue to the end. Select rows using a step of 2.
print(f"Values greater than 75:{data[data>75]}") # The filtered result is a one-dimensional array 
print(f"Values divisible by 20:{data[data % 20==0]}") # The filtered result is a one-dimensional array