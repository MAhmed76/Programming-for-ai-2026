from pathlib import Path
import os
import joblib
import gradio as gr
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

WEEK = Path(__file__).resolve().parent
pipeline = joblib.load(WEEK / "digit_pipeline.joblib")

digits = load_digits()
X = digits.images.reshape(len(digits.images), -1)
y = digits.target

X_dev, X_test, y_dev, y_test = train_test_split(
    X, y, test_size=0.20, stratify=y, random_state=42
)

def predict_digit(index):
    index = int(index)
    one_row = X_test[index].reshape(1, -1)
    predicted = int(pipeline.predict(one_row)[0])
    image = X_test[index].reshape(8, 8) / 16
    result = f"Predicted: {predicted} | Recorded: {int(y_test[index])}"
    return image, result

demo = gr.Interface(
    fn=predict_digit,
    inputs=gr.Number(
        value=0, minimum=0, maximum=len(X_test) - 1,
        precision=0, label="Held-out image index"
    ),
    outputs=[gr.Image(label="Selected image"), gr.Textbox(label="Result")],
    title="Handwritten Digit Classifier"
)

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7860))
    )