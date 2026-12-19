
import joblib
from pathlib import Path

# Locate the saved model
BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "spam_model.pkl"

# Load trained model
model = joblib.load(MODEL_PATH)


def predict_message(message):

    # Predict message category
    prediction = model.predict([message])[0]

    # Get prediction scores
    probabilities = model.predict_proba([message])[0]

    # Find spam probability using class labels
    classes = list(model.classes_)

    spam_index = classes.index("spam")

    spam_score = probabilities[spam_index] * 100

    return {
        "prediction": prediction,
        "spam_score": round(float(spam_score), 2)
    }
