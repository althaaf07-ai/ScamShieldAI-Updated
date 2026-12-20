# 🛡️ ScamShieldAI

### AI-Powered SMS & URL Scam Detection System

ScamShieldAI is an intelligent cybersecurity project designed to identify suspicious SMS messages and potentially malicious URLs using Machine Learning and rule-based detection techniques.

The system analyzes message content, identifies spam patterns, evaluates suspicious URL characteristics, and generates risk scores to help users recognize potential online scams.

## 🚀 Features

- **SMS Spam Detection:** Uses Machine Learning to classify SMS messages as Spam or Ham.
- **URL Risk Analysis:** Examines URLs for suspicious characteristics.
- **Risk Scoring:** Assigns risk scores to URLs based on detected warning signs.
- **Rule-Based Detection:** Identifies suspicious keywords, IP-based URLs, and insecure HTTP connections.
- **Text Preprocessing:** Cleans and prepares SMS data for machine learning.
- **Trained ML Model:** Uses a saved classification model and TF-IDF vectorizer.

## 🧠 Technologies Used

| Technology      | Purpose                   |
| --------------- | ------------------------- |
| Python          | Core programming language |
| Pandas          | Dataset processing        |
| NumPy           | Numerical operations      |
| Scikit-learn    | Machine Learning          |
| TF-IDF          | Text feature extraction   |
| Joblib / Pickle | Model persistence         |
| Git & GitHub    | Version control           |

## 📂 Project Structure

```text
ScamShieldAI/
│
├── app.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── analysis_history.csv
│
├── models/
│   ├── spam_model.pkl
│   └── tfidf_vectorizer.joblib
│
├── src/
│   ├── __init__.py
│   ├── data_preprocessing.py
│   ├── history.py
│   ├── rule_engine.py
│   ├── text_detector.py
│   ├── train_model.py
│   └── url_analyzer.py
│
├── reports/
│   ├── classification_report.csv
│   ├── confusion_matrix.png
│   └── metrics.csv
│
├── test_url.py
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ How It Works

### 1. SMS Detection

- Accepts an SMS message.
- Preprocesses the input text.
- Converts text into numerical features using TF-IDF.
- Uses the trained ML model to classify the message.
- Returns a Spam or Ham prediction.

### 2. URL Analysis

- Accepts a URL as input.
- Checks for suspicious URL characteristics.
- Identifies potentially risky keywords.
- Evaluates HTTP and HTTPS usage.
- Generates a risk score based on detected indicators.

### 3. Risk Evaluation

The URL analyzer considers indicators such as:

- IP addresses used instead of domain names.
- Insecure HTTP connections.
- Suspicious keywords.
- Other potentially unusual URL characteristics.

## 💻 Installation

**Step 1: Clone the repository**

```bash
git clone https://github.com/althaaf07-ai/ScamShieldAI.git
```

**Step 2: Navigate into the project**

```bash
cd ScamShieldAI
```

**Step 3: Create a virtual environment**

```bash
python -m venv venv
```

**Step 4: Activate the environment (Windows)**

```powershell
venv\Scripts\activate
```

**Step 5: Install dependencies**

Create a `requirements.txt` containing the dependencies used by the project, then run:

```bash
pip install -r requirements.txt
```

**Step 6: Run the application**

```bash
python app.py
```

## 📊 Machine Learning

The SMS detection component uses:

- Text preprocessing
- TF-IDF feature extraction
- A trained classification model
- Spam and Ham classification

The trained model and vectorizer are stored in the `models/` directory.

## 🔮 Future Enhancements

- Real-time phishing website detection.
- Deep Learning-based SMS classification.
- Browser extension integration.
- Advanced URL reputation analysis.
- Improved detection using continuously updated datasets.
- User-friendly cybersecurity dashboard.

## 👨‍💻 Author

**Ahamed Althaaf**

AI & Data Science Student | Aspiring Data Scientist | Machine Learning Enthusiast

GitHub: https://github.com/althaaf07-ai

---

⭐ If you find this project interesting, consider starring the repository!

**Disclaimer:** ScamShieldAI is an educational cybersecurity project. Its predictions are indicators of potential risk and should not be treated as a guarantee that a message or URL is safe or malicious.
