import numpy as np

patient_data = np.array([
    [101, 45, 38.5, 100, 92],
    [102, 23, 36.8, 75, 98],
    [103, 67, 39.1, 110, 89],
    [104, 54, 37.0, 80, 96],
    [105, 34, 38.0, 95, 93],
    [106, 72, 36.5, 70, 97],
], dtype=float)

# 1. Display shape, dimensions, size, and data type.
print(f"Shape: {patient_data.shape}")
print(f"Dimensions: {patient_data.ndim}")
print(f"Size: {patient_data.size}")
print(f"Data Type: {patient_data.dtype}")

# 2a. Extract patient IDs.
patient_ids = patient_data[:, 0].astype(int)
print(f"patient_ids: {patient_ids}")

# 2b. Extract the four clinical feature columns
# Clinical feature columns:
# 0 = age
# 1 = temperature
# 2 = blood pressure
# 3 = oxygen saturation
features = patient_data[:,1:]
print(f"Clinical Features: {features}")

age = features[:,0]
temp = features[:,1]
blood_pressure = features[:,2]
oxygen = features[:,3]

# 3a. Calculate the average age.
average_age = age.mean()
print(f"average_age : {average_age:.2f}")

# 3b. Averages of clinical features
features_means = features.mean(axis=0)

print("Age:", round(features_means[0], 2))
print("Temperature:", round(features_means[1], 2))
print("Blood pressure:", round(features_means[2], 2))
print("Oxygen saturation:", round(features_means[3], 2))


# 4. Select patients older than 60, hotter than 38 °C, and below 94% oxygen.
older_than_60 = patient_data[age > 60]
print(f"Patients older than 60: {older_than_60}")

hotter_than_38 = patient_data[temp > 38]
print(f"Patients hotter than 38: {hotter_than_38}")

oxygen_below_94 = patient_data[oxygen < 94]
print(f"Patients oxygen below 94: {oxygen_below_94}")

# 5. Create high_risk_mask for temperature > 38 and oxygen < 94; report its count and IDs.
high_risk_mask = ((temp > 38) & (oxygen < 94))
print(f"Count High Risk: {np.count_nonzero(high_risk_mask)}")
print(f"High Risk Patient IDs: {patient_ids[high_risk_mask]}")

# 6. Normalize only the clinical feature columns with min-max normalization.
feature_min = features.min(axis=0) # calculates column-wise results.
feature_range = features.max(axis=0) - feature_min

# np.where(condition, value_if_true, value_if_false)
# For every value in feature_range, use 1 if the value is 0; otherwise keep the original range.
# safe_range = np.where(feature_range == 0, 1, feature_range) 
# normalized_features = (features - feature_min) / safe_range

normalized_features = (features - feature_min) / feature_range


print("\nNormalized clinical features:")
print(np.round(normalized_features, 2))


np.save("week05_Lab/data/patient_data.npy", patient_data)
loaded_npy = np.load("week05_Lab/data/patient_data.npy")

np.savetxt("week05_Lab/output/normalized_features.csv", normalized_features, delimiter=",", fmt="%.4f")
loaded_csv = np.loadtxt("week05_Lab/output/normalized_features.csv", delimiter=",")
