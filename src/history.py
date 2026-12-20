
import os
import pandas as pd
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
HISTORY_FILE = PROJECT_ROOT / "data" / "analysis_history.csv"

COLUMNS = [
    "timestamp",
    "analysis_type",
    "risk_score",
    "risk_level"
]


def save_analysis(analysis_type, risk_score, risk_level):
    """Save an analysis result to CSV."""

    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)

    new_record = pd.DataFrame([{
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "analysis_type": analysis_type,
        "risk_score": risk_score,
        "risk_level": risk_level
    }])

    if os.path.exists(HISTORY_FILE):
        new_record.to_csv(
            HISTORY_FILE,
            mode="a",
            header=False,
            index=False
        )
    else:
        new_record.to_csv(
            HISTORY_FILE,
            index=False
        )


def load_history():
    """Load saved analysis history."""

    if os.path.exists(HISTORY_FILE):
        return pd.read_csv(HISTORY_FILE)

    return pd.DataFrame(columns=COLUMNS)


def clear_history():
    """Clear saved analysis history."""

    if os.path.exists(HISTORY_FILE):
        os.remove(HISTORY_FILE)
