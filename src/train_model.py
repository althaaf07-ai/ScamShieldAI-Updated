
import pandas as pd
import joblib

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "raw" / "SMSSpamCollection"

MODEL_DIR = BASE_DIR / "models"

MODEL_PATH = MODEL_DIR / "spam_model.pkl"


# ==========================================
# 2. LOAD DATASET
# ==========================================

print("Loading dataset...")

if not DATA_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found at: {DATA_PATH}"
    )

df = pd.read_csv(
    DATA_PATH,
    sep="\t",
    header=None,
    names=["label", "message"],
    encoding="utf-8"
)

# Keep only ham and spam records
df = df[df["label"].isin(["ham", "spam"])]

# Remove missing values
df = df.dropna(subset=["message"])

# Remove empty messages
df["message"] = df["message"].astype(str).str.strip()
df = df[df["message"] != ""]

# Remove duplicate messages
df = df.drop_duplicates()

df = df.reset_index(drop=True)


# ==========================================
# 3. DISPLAY DATASET INFORMATION
# ==========================================

print("\nDataset loaded successfully!")

print("Total messages:", len(df))

print("\nLabel distribution:")
print(df["label"].value_counts())

print("\nFirst five messages:")
print(df.head())


# ==========================================
# 4. PREPARE TRAINING DATA
# ==========================================

X = df["message"]
y = df["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining messages:", len(X_train))
print("Testing messages:", len(X_test))


# ==========================================
# 5. BUILD MACHINE LEARNING MODEL
# ==========================================

print("\nTraining model...")

model = Pipeline([

    (
        "tfidf",
        TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            max_features=10000
        )
    ),

    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            class_weight="balanced"
        )
    )

])


# ==========================================
# 6. TRAIN MODEL
# ==========================================

model.fit(X_train, y_train)


# ==========================================
# 7. MAKE PREDICTIONS
# ==========================================

y_pred = model.predict(X_test)


# ==========================================
# 8. MODEL EVALUATION
# ==========================================

accuracy = accuracy_score(y_test, y_pred)

precision = precision_score(
    y_test,
    y_pred,
    pos_label="spam"
)

recall = recall_score(
    y_test,
    y_pred,
    pos_label="spam"
)

f1 = f1_score(
    y_test,
    y_pred,
    pos_label="spam"
)


print("\n================================")
print("       MODEL EVALUATION")
print("================================")

print(f"Accuracy:  {accuracy:.4f}")
print(f"Precision: {precision:.4f}")
print(f"Recall:    {recall:.4f}")
print(f"F1 Score:  {f1:.4f}")


# ==========================================
# 9. CLASSIFICATION REPORT
# ==========================================

print("\nClassification Report:")

print(
    classification_report(
        y_test,
        y_pred,
        labels=["ham", "spam"],
        zero_division=0
    )
)


# ==========================================
# 10. CONFUSION MATRIX
# ==========================================

print("\nConfusion Matrix:")

print(
    confusion_matrix(
        y_test,
        y_pred,
        labels=["ham", "spam"]
    )
)


# ==========================================
# 11. SAVE TRAINED MODEL
# ==========================================

MODEL_DIR.mkdir(
    parents=True,
    exist_ok=True
)

joblib.dump(model, MODEL_PATH)

print("\n================================")
print("Model saved successfully!")
print("Location:", MODEL_PATH)
print("================================")
