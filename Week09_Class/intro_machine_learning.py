import pandas as pd                                                         # Import Pandas for working with tabular data
from sklearn.model_selection import train_test_split                        # Split data into training and testing sets
from sklearn.tree import DecisionTreeClassifier                             # Import the Decision Tree classification algorithm
from sklearn.metrics import accuracy_score, confusion_matrix                # Import model evaluation metrics

students = pd.read_csv("Week08_Class/data/students_data.csv")               # Load the student dataset

X = students[["attendance", "assignment", "midterm"]]               # Select input features
y = students["passed"]                                                      # Select the target variable (Pass/Fail)

# Split data: 80% training, 20% testing; preserve class proportions and ensure reproducibility
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size = 0.2, stratify = y, random_state = 42)

model = DecisionTreeClassifier(max_depth=3, random_state=42)                # Create a Decision Tree with maximum depth 3
model.fit(X_train, y_train)                                                 # Train the model using training features and known outcomes

predictions = model.predict(X_test)                                         # Predict Pass/Fail outcomes for unseen test records

print(f"Train: {model.score(X_train, y_train):.2%}")                        # Display training accuracy as a percentage
print(f"Test: {model.score(X_test, y_test):.2%}")                           # Display testing accuracy as a percentage
print(confusion_matrix(y_test, predictions, labels=[0, 1]))                 # Display [[TN, FP], [FN, TP]]