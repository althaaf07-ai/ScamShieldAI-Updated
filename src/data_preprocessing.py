
# ============================================================
# ScamShieldAI - SMS DATA PREPROCESSING
# ============================================================

import re
import logging
import joblib
import pandas as pd

from pathlib import Path
from scipy.sparse import save_npz
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer


# ============================================================
# 1. CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATASET_PATH = PROJECT_ROOT / "data" / "raw" / "spam.csv"

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
MODEL_DIR = PROJECT_ROOT / "models"

TEST_SIZE = 0.20
RANDOM_STATE = 42
MAX_FEATURES = 5000

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)


# ============================================================
# 2. LOAD DATASET
# ============================================================

def load_dataset(path):

    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {path}\n"
            "Place spam.csv inside the data folder."
        )

    df = pd.read_csv(path, encoding="latin-1")

    # Identify dataset columns
    column_map = {
        str(col).strip().lower(): col
        for col in df.columns
    }

    if "label" in column_map and "message" in column_map:
        label_col = column_map["label"]
        message_col = column_map["message"]

    elif "v1" in column_map and "v2" in column_map:
        label_col = column_map["v1"]
        message_col = column_map["v2"]

    else:
        # Fallback: use first two columns
        if len(df.columns) < 2:
            raise ValueError("Dataset must contain at least two columns.")

        label_col = df.columns[0]
        message_col = df.columns[1]

    df = df[[label_col, message_col]].copy()

    df.columns = ["label", "message"]

    logging.info(f"Records loaded: {len(df)}")

    return df


# ============================================================
# 3. DATA CLEANING
# ============================================================


def clean_dataset(df):

    # Remove missing values
    df = df.dropna(subset=["label", "message"]).copy()

    # Standardize labels
    df["label"] = (
        df["label"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    # Display original labels for debugging
    print("\nOriginal label values:")
    print(df["label"].value_counts())

    # Support both text and numerical labels
    label_mapping = {
        "ham": 0,
        "spam": 1,
        "0": 0,
        "1": 1
    }

    df["label"] = df["label"].map(label_mapping)

    # Stop if unexpected labels are found
    if df["label"].isnull().any():
        raise ValueError(
            "Unexpected labels found in dataset. "
            "Check the original label values above."
        )

    # Convert messages to strings
    df["message"] = df["message"].astype(str).str.strip()

    # Remove empty messages
    df = df[df["message"] != ""].copy()

    # Check duplicates
    duplicate_count = df.duplicated().sum()

    print("\nDuplicate messages:", duplicate_count)

    # Remove duplicates
    df = df.drop_duplicates().reset_index(drop=True)

    print("\nRecords after cleaning:", len(df))

    return df



# ============================================================
# 4. TEXT PREPROCESSING
# ============================================================

def clean_text(text):

    text = str(text).lower()

    # Replace URLs with a common token
    text = re.sub(
        r"https?://\S+|www\.\S+",
        " url ",
        text
    )

    # Replace email addresses
    text = re.sub(
        r"\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b",
        " email ",
        text
    )

    # Replace numbers with a common token
    text = re.sub(r"\d+", " number ", text)

    # Remove punctuation and special characters
    text = re.sub(r"[^a-z\s]", " ", text)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text


# ============================================================
# 5. CREATE CLEAN MESSAGE COLUMN
# ============================================================

def preprocess_messages(df):

    df["clean_message"] = df["message"].apply(clean_text)

    # Remove messages that become empty
    df = df[df["clean_message"] != ""].copy()

    logging.info("Text preprocessing completed.")

    return df.reset_index(drop=True)


# ============================================================
# 6. DISPLAY DATASET INFORMATION
# ============================================================

def display_information(df):

    print("\n========== DATASET SUMMARY ==========")

    print("Total messages:", len(df))

    print("\nLabel distribution:")
    print(df["label"].value_counts().rename(index={
        0: "Ham",
        1: "Spam"
    }))

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nFirst five cleaned messages:")
    print(df[["label", "clean_message"]].head())


# ============================================================
# 7. TRAIN-TEST SPLIT
# ============================================================

def split_dataset(df):

    X = df["clean_message"]
    y = df["label"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y
    )

    logging.info("Train-test split completed.")

    return X_train, X_test, y_train, y_test


# ============================================================
# 8. TF-IDF FEATURE EXTRACTION
# ============================================================

def extract_features(X_train, X_test):

    tfidf = TfidfVectorizer(
        max_features=MAX_FEATURES,
        stop_words="english",
        ngram_range=(1, 2),
        sublinear_tf=True,
        min_df=2
    )

    # Learn vocabulary only from training data
    X_train_tfidf = tfidf.fit_transform(X_train)

    # Apply learned vocabulary to test data
    X_test_tfidf = tfidf.transform(X_test)

    logging.info("TF-IDF feature extraction completed.")

    return tfidf, X_train_tfidf, X_test_tfidf


# ============================================================
# 9. SAVE PROCESSED DATA
# ============================================================

def save_processed_data(
    df,
    tfidf,
    X_train,
    X_test,
    y_train,
    y_test
):

    # Save cleaned dataset
    df.to_csv(
        PROCESSED_DIR / "cleaned_spam_dataset.csv",
        index=False
    )

    # Save TF-IDF matrices
    save_npz(
        PROCESSED_DIR / "X_train.npz",
        X_train
    )

    save_npz(
        PROCESSED_DIR / "X_test.npz",
        X_test
    )

    # Save labels
    y_train.to_csv(
        PROCESSED_DIR / "y_train.csv",
        index=False,
        header=["label"]
    )

    y_test.to_csv(
        PROCESSED_DIR / "y_test.csv",
        index=False,
        header=["label"]
    )

    # Save TF-IDF vectorizer
    joblib.dump(
        tfidf,
        MODEL_DIR / "tfidf_vectorizer.joblib"
    )

    logging.info("All processed files saved successfully.")


# ============================================================
# 10. MAIN EXECUTION
# ============================================================

def main():

    print("\n====================================")
    print("       ScamShieldAI")
    print("       DATA PREPROCESSING")
    print("====================================")

    # Load dataset
    df = load_dataset(DATASET_PATH)

    # Clean dataset
    df = clean_dataset(df)

    # Clean SMS messages
    df = preprocess_messages(df)

    # Display summary
    display_information(df)

    # Split dataset
    X_train, X_test, y_train, y_test = split_dataset(df)

    # Apply TF-IDF
    tfidf, X_train_tfidf, X_test_tfidf = extract_features(
        X_train,
        X_test
    )

    # Display feature information
    print("\n========== TF-IDF RESULTS ==========")

    print("Training feature shape:", X_train_tfidf.shape)
    print("Testing feature shape:", X_test_tfidf.shape)

    print("\nTraining messages:", len(y_train))
    print("Testing messages:", len(y_test))

    print("\nVocabulary size:", len(tfidf.vocabulary_))

    # Save everything
    save_processed_data(
        df,
        tfidf,
        X_train_tfidf,
        X_test_tfidf,
        y_train,
        y_test
    )

    print("\n====================================")
    print("PREPROCESSING COMPLETED SUCCESSFULLY!")
    print("====================================")


# ============================================================
# 11. RUN PROGRAM
# ============================================================

if __name__ == "__main__":
    main()
