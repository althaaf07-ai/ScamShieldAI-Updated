
import pandas as pd
import joblib
import matplotlib.pyplot as plt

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
    confusion_matrix,
    ConfusionMatrixDisplay
)


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "raw" / "SMSSpamCollection"

MODEL_DIR = BASE_DIR / "models"
MODEL_PATH = MODEL_DIR / "spam_model.pkl"

REPORT_DIR = BASE_DIR / "reports"


# ==========================================
# 2. LOAD DATASET
# ==========================================

print("\nLoading dataset...")

if not DATA_PATH.exists():
    raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

df = pd.read_csv(
    DATA_PATH,
    sep="\t",
    header=None,
    names=["label", "message"],
    encoding="utf-8"
)

df = df[df["label"].isin(["ham", "spam"])]

df = df.dropna(subset=["message"])

df["message"] = df["message"].astype(str).str.strip()

df = df[df["message"] != ""]

df = df.drop_duplicates().reset_index(drop=True)

print("\nDataset loaded successfully!")
print("Total messages:", len(df))

print("\nLabel distribution:")
print(df["label"].value_counts())


# ==========================================
# 3. PREPARE DATA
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
# 4. BUILD MODEL
# ==========================================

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
# 5. TRAIN MODEL
# ==========================================

print("\nTraining SMS spam detection model...")

model.fit(X_train, y_train)

print("Training completed!")


# ==========================================
# 6. PREDICTIONS
# ==========================================

y_pred = model.predict(X_test)


# ==========================================
# 7. EVALUATION METRICS
# ==========================================

accuracy = accuracy_score(y_test, y_pred)

precision = precision_score(
    y_test,
    y_pred,
    pos_label="spam",
    zero_division=0
)

recall = recall_score(
    y_test,
    y_pred,
    pos_label="spam",
    zero_division=0
)

f1 = f1_score(
    y_test,
    y_pred,
    pos_label="spam",
    zero_division=0
)


print("\n====================================")
print("       MODEL EVALUATION RESULTS")
print("====================================")

print(f"Accuracy:  {accuracy * 100:.2f}%")
print(f"Precision: {precision * 100:.2f}%")
print(f"Recall:    {recall * 100:.2f}%")
print(f"F1-Score:  {f1 * 100:.2f}%")


# ==========================================
# 8. CLASSIFICATION REPORT
# ==========================================

report = classification_report(
    y_test,
    y_pred,
    labels=["ham", "spam"],
    zero_division=0,
    output_dict=True
)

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
# 9. CONFUSION MATRIX
# ==========================================

cm = confusion_matrix(
    y_test,
    y_pred,
    labels=["ham", "spam"]
)

print("\nConfusion Matrix:")
print(cm)


# ==========================================
# 10. SAVE EVALUATION REPORTS
# ==========================================

REPORT_DIR.mkdir(parents=True, exist_ok=True)

MODEL_DIR.mkdir(parents=True, exist_ok=True)

metrics = pd.DataFrame({
    "Metric": [
        "Accuracy",
        "Precision",
        "Recall",
        "F1-Score"
    ],
    "Score": [
        accuracy,
        precision,
        recall,
        f1
    ]
})

metrics.to_csv(
    REPORT_DIR / "metrics.csv",
    index=False
)

pd.DataFrame(report).transpose().to_csv(
    REPORT_DIR / "classification_report.csv"
)

print("\nEvaluation reports saved successfully!")


# ==========================================
# 11. SAVE CONFUSION MATRIX IMAGE
# ==========================================

display = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=["Ham", "Spam"]
)

display.plot(cmap="Blues", values_format="d")

plt.title("ScamShieldAI - SMS Confusion Matrix")

plt.tight_layout()

plt.savefig(
    REPORT_DIR / "confusion_matrix.png",
    dpi=300
)

plt.close()

print("Confusion matrix image saved!")


# ==========================================
# 12. SAVE TRAINED MODEL
# ==========================================

joblib.dump(model, MODEL_PATH)

print("\n====================================")
print("       TRAINING COMPLETED")
print("====================================")

print("Model saved at:", MODEL_PATH)

print("Reports saved at:", REPORT_DIR)

print("\nAll operations completed successfully!")
