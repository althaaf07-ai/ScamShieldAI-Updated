# 🛡️ ScamShieldAI

### AI-Powered SMS Spam & Malicious URL Detection System

ScamShieldAI is an AI-powered cybersecurity application designed to detect suspicious SMS messages and potentially malicious URLs using Machine Learning, rule-based detection, and VirusTotal threat intelligence.

The application provides an interactive Streamlit dashboard that analyzes messages and URLs, calculates risk scores, identifies suspicious indicators, and generates downloadable PDF security reports.

## 🚀 Features

- **SMS Spam Detection:** Machine Learning-based classification of SMS messages as Spam or Ham.
- **URL Risk Analysis:** Identifies suspicious URL characteristics and potential phishing indicators.
- **AI-Based Risk Scoring:** Calculates risk scores using detection rules.
- **VirusTotal Integration:** Uses VirusTotal threat intelligence to retrieve URL security information.
- **Rule-Based Detection:** Detects suspicious keywords, IP-based URLs, and insecure HTTP connections.
- **PDF Report Generation:** Generates downloadable PDF reports containing analysis results.
- **Analysis History:** Stores and displays previous analysis records.
- **Interactive Dashboard:** Provides a user-friendly Streamlit interface.
- **Threat Classification:** Displays security risk classifications and warning indicators.

## 🧠 Technologies Used

| Technology      | Purpose                   |
| --------------- | ------------------------- |
| Python          | Core programming          |
| Streamlit       | Interactive web dashboard |
| Pandas          | Data processing           |
| NumPy           | Numerical operations      |
| Scikit-learn    | Machine Learning          |
| TF-IDF          | Text feature extraction   |
| Joblib / Pickle | Model persistence         |
| ReportLab       | PDF report generation     |
| VirusTotal API  | URL threat intelligence   |
| Git & GitHub    | Version control           |

## 📂 Project Structure

```text
ScamShieldAI/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── analysis_history.csv
│
├── models/
│
├── src/
│   ├── __init__.py
│   ├── data_preprocessing.py
│   ├── history.py
│   ├── pdf_report.py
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
└── test.py
```

_Note: Adjust the structure above to match the actual files in your repository._

## ⚙️ How It Works

### 1. SMS Spam Detection

- Accepts SMS text from the user.
- Preprocesses the message.
- Converts text into numerical features using TF-IDF.
- Applies a trained Machine Learning model.
- Predicts Spam or Ham.

### 2. URL Security Analysis

- Accepts a URL for analysis.
- Checks suspicious URL characteristics.
- Detects potentially risky keywords.
- Evaluates HTTP and HTTPS usage.
- Calculates a URL risk score.

### 3. VirusTotal Threat Intelligence

- Integrates with the VirusTotal API.
- Retrieves URL reputation information.
- Displays available security detection results.
- Provides additional threat intelligence for URL analysis.

### 4. PDF Security Reports

- Generates downloadable PDF reports.
- Includes URL analysis results.
- Displays risk classifications and security indicators.

### 5. Analysis History

- Saves previous analysis records.
- Displays historical analysis information.
- Supports history management.

## 💻 Installation

### Step 1: Clone the repository

```bash
git clone https://github.com/althaaf07-ai/ScamShieldAI.git
```

### Step 2: Navigate into the project

```bash
cd ScamShieldAI
```

### Step 3: Create a virtual environment

```bash
python -m venv venv
```

### Step 4: Activate the environment

Windows PowerShell:

```powershell
venv\Scripts\activate
```

### Step 5: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure VirusTotal API

Create a file named `.streamlit/secrets.toml`:

```toml
VIRUSTOTAL_API_KEY = "YOUR_API_KEY"
```

Replace the placeholder with your own API key.

**Important:** Never upload your API key or `secrets.toml` file to GitHub.

### Step 7: Run the application

```bash
streamlit run app.py
```

Open the local Streamlit URL displayed in your terminal.

## 📊 Machine Learning

The SMS detection component uses:

- Text preprocessing
- TF-IDF feature extraction
- Trained classification model
- Spam and Ham classification

The trained model and vectorizer are stored in the `models/` directory.

## 🔮 Future Enhancements

- Real-time phishing website detection.
- Deep Learning-based SMS classification.
- Browser extension integration.
- Advanced URL reputation analysis.
- Improved detection using continuously updated datasets.
- Cloud deployment and monitoring.

## 👨‍💻 Author

**Ahamed Althaaf**

AI & Data Science Student | Aspiring Data Scientist | Machine Learning Enthusiast

GitHub: https://github.com/althaaf07-ai

---

⭐ If you find this project interesting, consider starring the repository!

**Disclaimer:** ScamShieldAI is an educational cybersecurity project. Its predictions indicate potential risks and do not guarantee that a message or URL is safe or malicious.
