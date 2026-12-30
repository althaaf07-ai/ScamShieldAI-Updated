from __future__ import annotations

from datetime import datetime
from io import BytesIO
from math import ceil
from pathlib import Path
from xml.sax.saxutils import escape

import pandas as pd
import streamlit as st
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from src.history import clear_history, load_history, save_analysis
from src.rule_engine import calculate_rule_score, detect_scam_patterns
from src.text_detector import predict_message
from src.url_analyzer import analyze_url
from ui_components import (
    load_styles,
    render_footer,
    render_globe_scene,
    render_how_it_works,
    render_safety_tips,
    render_scam_types,
    render_top_nav,
)


# -----------------------------------------------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="ScamShield AI | Link Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)
load_styles()
render_top_nav()


# -----------------------------------------------------------------------------
# PATHS AND SESSION STATE
# -----------------------------------------------------------------------------
PROJECT_DIR = Path(__file__).resolve().parent
REPORT_DIR = PROJECT_DIR / "reports"
METRICS_PATH = REPORT_DIR / "metrics.csv"
CLASSIFICATION_REPORT_PATH = REPORT_DIR / "classification_report.csv"
CONFUSION_MATRIX_PATH = REPORT_DIR / "confusion_matrix.png"
DATASET_PATH = PROJECT_DIR / "data" / "raw" / "SMSSpamCollection"

for key, default in {
    "url_result": None,
    "url_error": None,
    "message_result": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# -----------------------------------------------------------------------------
# SHARED HELPERS
# -----------------------------------------------------------------------------
def risk_level(score: float | int) -> str:
    score = float(score)
    if score >= 60:
        return "HIGH"
    if score >= 30:
        return "MEDIUM"
    return "LOW"


def risk_token(score: float | int) -> str:
    return {"LOW": "safe", "MEDIUM": "warning", "HIGH": "danger"}[risk_level(score)]


def display_risk(score: float | int) -> None:
    level = risk_level(score)
    if level == "HIGH":
        st.error("HIGH RISK — Suspicious signals detected")
        st.write(
            "Several suspicious indicators were found. Do not continue through this link. "
            "Use the organisation's official app or a known website address instead."
        )
    elif level == "MEDIUM":
        st.warning("REVIEW — Some risk signals detected")
        st.write(
            "Some suspicious characteristics were found. Verify the request through an "
            "independent, official channel before taking action."
        )
    else:
        st.success("NO THREATS DETECTED BY THESE CHECKS")
        st.write(
            "The current checks did not identify strong warning signals. This is not a "
            "guarantee that the website is genuine or safe."
        )


def generate_pdf_report(report_data: dict) -> bytes:
    """Create a PDF report from already-computed analysis results."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle", parent=styles["Title"], textColor=colors.HexColor("#12304F"), fontSize=21
    )
    cell_style = ParagraphStyle(
        "CellStyle", parent=styles["Normal"], fontSize=9, leading=13, splitLongWords=1
    )
    elements = [
        Paragraph("SCAMSHIELD AI — SECURITY REPORT", title_style),
        Spacer(1, 15),
        Paragraph("Generated: " + datetime.now().strftime("%d-%m-%Y %H:%M:%S"), styles["Normal"]),
        Spacer(1, 20),
    ]
    table_data = [[Paragraph("<b>Field</b>", cell_style), Paragraph("<b>Analysis Result</b>", cell_style)]]
    for key, value in report_data.items():
        if isinstance(value, list):
            value = ", ".join(str(item) for item in value) or "None"
        table_data.append(
            [Paragraph(escape(str(key)), cell_style), Paragraph(escape(str(value)), cell_style)]
        )
    table = Table(table_data, colWidths=[2 * inch, 4 * inch], repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#12304F")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#B7C5D4")),
                ("PADDING", (0, 0), (-1, -1), 8),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    elements.extend(
        [
            table,
            Spacer(1, 25),
            Paragraph(
                "Disclaimer: Automated checks can miss threats or produce false positives. "
                "Verify important requests independently.",
                styles["Italic"],
            ),
        ]
    )
    doc.build(elements)
    return buffer.getvalue()


def load_clean_dataset_summary() -> pd.DataFrame | None:
    """Read the dataset with the same cleaning steps used by train_model.py."""
    if not DATASET_PATH.exists():
        return None
    dataset = pd.read_csv(
        DATASET_PATH,
        sep="\t",
        header=None,
        names=["label", "message"],
        encoding="utf-8",
    )
    dataset = dataset[dataset["label"].isin(["ham", "spam"])]
    dataset = dataset.dropna(subset=["message"])
    dataset["message"] = dataset["message"].astype(str).str.strip()
    dataset = dataset[dataset["message"] != ""]
    return dataset.drop_duplicates().reset_index(drop=True)


# -----------------------------------------------------------------------------
# MODEL PERFORMANCE (OFFLINE EVALUATION FILES)
# -----------------------------------------------------------------------------
def render_model_performance() -> None:
    st.markdown(
        '<div class="ss-section-kicker">MODEL INSIGHTS</div>'
        '<div class="ss-section-title">Message classifier performance</div>'
        '<div class="ss-section-copy">Offline evaluation of the SMS spam classifier on its held-out test set. '
        'These metrics are separate from live URL risk scores.</div>',
        unsafe_allow_html=True,
    )

    if not METRICS_PATH.exists():
        st.info(
            "No saved model evaluation was found. Run `python src/train_model.py` "
            "from the project root to create the report files."
        )
        return

    try:
        metrics_df = pd.read_csv(METRICS_PATH)
        if not {"Metric", "Score"}.issubset(metrics_df.columns):
            st.error("reports/metrics.csv must contain the columns Metric and Score.")
            return
        metric_values = {
            str(row["Metric"]).strip().lower(): float(row["Score"])
            for _, row in metrics_df.iterrows()
        }
    except (OSError, ValueError, TypeError, pd.errors.ParserError) as exc:
        st.error(f"Could not read saved model metrics: {exc}")
        return

    metric_specs = [
        ("accuracy", "ACCURACY"),
        ("precision", "PRECISION · SPAM"),
        ("recall", "RECALL · SPAM"),
        ("f1-score", "F1 SCORE · SPAM"),
    ]
    metric_cols = st.columns(4)
    for col, (key, label) in zip(metric_cols, metric_specs):
        value = metric_values.get(key)
        col.metric(label, f"{value:.2%}" if value is not None else "N/A")

    try:
        updated = datetime.fromtimestamp(METRICS_PATH.stat().st_mtime)
        st.caption("Evaluation file last saved: " + updated.strftime("%d %b %Y, %I:%M %p"))
    except OSError:
        pass

    left, right = st.columns([1, 1], gap="large")
    with left:
        st.subheader("Confusion matrix")
        if CONFUSION_MATRIX_PATH.exists():
            st.image(
                str(CONFUSION_MATRIX_PATH),
                caption="Actual versus predicted labels: Ham and Spam.",
                use_container_width=True,
            )
        else:
            st.info("reports/confusion_matrix.png was not found.")

    with right:
        st.subheader("Dataset overview")
        try:
            dataset = load_clean_dataset_summary()
        except (OSError, ValueError, UnicodeError, pd.errors.ParserError) as exc:
            dataset = None
            st.warning(f"Could not read the source dataset: {exc}")

        if dataset is not None:
            counts = dataset["label"].value_counts().reindex(["ham", "spam"], fill_value=0)
            total = int(len(dataset))
            ham = int(counts["ham"])
            spam = int(counts["spam"])
            a, b, c = st.columns(3)
            a.metric("TOTAL SAMPLES", f"{total:,}")
            b.metric("HAM", f"{ham:,}")
            c.metric("SPAM", f"{spam:,}")
            st.bar_chart(counts.rename(index={"ham": "Ham", "spam": "Spam"}))

            # Match train_model.py: test_size=0.20, stratify=y.
            test_samples = ceil(total * 0.20)
            train_samples = total - test_samples
            train_col, test_col = st.columns(2)
            train_col.metric("TRAINING SAMPLES", f"{train_samples:,}")
            test_col.metric("TEST SAMPLES", f"{test_samples:,}")
            st.caption(
                "Sample counts use the same cleaned dataset and 80/20 split settings "
                "as src/train_model.py."
            )
        else:
            st.info("Dataset overview unavailable: data/raw/SMSSpamCollection was not found.")

        st.subheader("Model configuration")
        st.markdown(
            """
            - **Classifier:** Logistic Regression
            - **Text features:** TF-IDF
            - **N-grams:** Unigrams and bigrams (1–2)
            - **Maximum features:** 10,000
            - **Class balancing:** `balanced`
            - **Evaluation split:** 80% training / 20% testing
            - **Split strategy:** Stratified, `random_state=42`
            """
        )

    if CLASSIFICATION_REPORT_PATH.exists():
        st.subheader("Detailed classification report")
        try:
            report_df = pd.read_csv(CLASSIFICATION_REPORT_PATH, index_col=0)
            with st.expander("View class precision, recall, F1-score and support"):
                st.dataframe(report_df, use_container_width=True)
        except (OSError, ValueError, pd.errors.ParserError) as exc:
            st.warning(f"Could not read the classification report: {exc}")


# -----------------------------------------------------------------------------
# SIDEBAR
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🛡️ ScamShield AI")
    st.caption("LINK & MESSAGE INTELLIGENCE")
    st.divider()
    st.markdown("**SYSTEM STATUS**")
    st.success("Application online")
    st.success("Message classifier available")
    st.success("URL analysis available")
    st.success("PDF reporting available")
    st.divider()
    st.markdown("**RECENT ACTIVITY**")
    history = load_history()
    if history.empty:
        st.caption("No scans saved yet.")
    else:
        st.dataframe(history.tail(8), use_container_width=True, hide_index=True)
    if st.button("Clear analysis history", use_container_width=True, key="sidebar_clear_history"):
        clear_history()
        st.session_state.url_result = None
        st.session_state.message_result = None
        st.rerun()


# -----------------------------------------------------------------------------
# MAIN WORKSPACE NAVIGATION
# -----------------------------------------------------------------------------
nav_options = ["URL Scanner", "Message Analysis", "Dashboard"]
if "workspace" not in st.session_state:
    st.session_state.workspace = "URL Scanner"
workspace = st.radio(
    "Workspace",
    nav_options,
    horizontal=True,
    label_visibility="collapsed",
    key="workspace",
)
st.markdown("<div style='height:.35rem'></div>", unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# URL SCANNER
# -----------------------------------------------------------------------------
if workspace == "URL Scanner":
    st.markdown('<div id="scanner"></div>', unsafe_allow_html=True)
    left, right = st.columns([1.08, 0.92], gap="large", vertical_alignment="center")
    scan_completed_now = False

    with left:
        st.markdown('<div class="ss-kicker">LINK INTELLIGENCE · QUICK CHECK</div>', unsafe_allow_html=True)
        st.markdown(
            '<h1 class="ss-title">Pause. Check.<br><span class="accent">Then click.</span></h1>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<p class="ss-lede">Drop in a suspicious link. ScamShield checks for warning signs '
            'and explains what it finds — without opening the submitted link in your browser.</p>',
            unsafe_allow_html=True,
        )
        with st.form("url_scanner_form", clear_on_submit=False, border=False):
            st.markdown('<div class="ss-panel-label">Paste a website link to inspect</div>', unsafe_allow_html=True)
            url_input = st.text_input(
                "Website URL",
                placeholder="https://example.com",
                label_visibility="collapsed",
                key="url_scanner_input",
            )
            submitted = st.form_submit_button("Check link  →", use_container_width=True)
        st.markdown(
            '<div class="ss-proofline"><span class="ss-pill"><span class="ss-dot"></span> No browser navigation</span>'
            '<span class="ss-pill">Explainable checks</span><span class="ss-pill">Private input field</span></div>',
            unsafe_allow_html=True,
        )

        if submitted:
            if not url_input.strip():
                st.session_state.url_error = "Paste a URL first so it can be checked."
                st.session_state.url_result = None
            else:
                st.session_state.url_error = None
                try:
                    with st.spinner("Checking URL signals…"):
                        # The existing backend analyzer is retained unchanged.
                        # This call does not navigate the visitor's browser to the URL.
                        result = analyze_url(url_input.strip())
                    if result.get("valid"):
                        st.session_state.url_result = result
                        scan_completed_now = True
                        save_analysis("URL", result["score"], risk_level(result["score"]))
                    else:
                        st.session_state.url_result = None
                        st.session_state.url_error = "This input was not accepted as a valid URL or IP address."
                except Exception as exc:
                    st.session_state.url_result = None
                    st.session_state.url_error = f"The URL analyzer could not complete this check: {exc}"

        if st.session_state.url_error:
            st.warning(st.session_state.url_error)

    with right:
        current_result = st.session_state.url_result
        scene_verdict = risk_token(current_result["score"]) if current_result else "idle"
        render_globe_scene(scene_verdict, scanning=scan_completed_now, height=430)

    # Result area appears after the scan form has updated session state.
    current_result = st.session_state.url_result
    if current_result is not None:
        st.markdown('<div class="ss-section-kicker">SCAN COMPLETE</div>', unsafe_allow_html=True)
        st.markdown('<div class="ss-section-title">Your link check</div>', unsafe_allow_html=True)
        score = int(current_result.get("score", 0))
        verdict = risk_level(score)
        card_cols = st.columns([1, 2], gap="large")
        with card_cols[0]:
            with st.container(border=True):
                st.markdown('<div class="ss-result-label">RISK SCORE</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="ss-result-title">{score}<span style="color:#8CA6C7;font-size:.8rem"> / 100</span></div>', unsafe_allow_html=True)
                display_risk(score)
        with card_cols[1]:
            with st.container(border=True):
                st.markdown('<div class="ss-result-label">DOMAIN CHECK</div>', unsafe_allow_html=True)
                domain_status = str(current_result.get("domain_status", "Not available"))
                st.markdown(f'<div class="ss-result-title">{escape(domain_status)}</div>', unsafe_allow_html=True)
                if current_result.get("typo_suggestion"):
                    st.warning("Possible lookalike or spelling suggestion: " + str(current_result["typo_suggestion"]))
                if current_result.get("flags"):
                    st.markdown("**Signals found**")
                    for flag in current_result["flags"]:
                        st.markdown(f'<div class="ss-reason">{escape(str(flag))}</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="ss-reason">No URL warning flags were returned by the current checks.</div>', unsafe_allow_html=True)
                if verdict == "HIGH":
                    st.markdown("**What to do next:** Avoid using this link. Visit the organisation through its official app or a website address you already know.")
                elif verdict == "MEDIUM":
                    st.markdown("**What to do next:** Pause and verify the request using an independent official contact method.")
                else:
                    st.markdown("**What to do next:** No threats detected by these checks. Still verify the domain before signing in or sharing information.")

        with st.expander("Technical details"):
            # st.code renders the scanned value as text, not as a clickable link.
            st.caption("Submitted address (displayed as plain text; not opened):")
            st.code(str(current_result.get("url", "")), language=None)
            st.write("Domain verification:", current_result.get("domain_status", "Not available"))
            if current_result.get("typo_suggestion"):
                st.write("Typo suggestion:", current_result["typo_suggestion"])

        report_data = {
            "Analysis Type": "URL Analysis",
            "URL": current_result.get("url", ""),
            "Risk Score": score,
            "Risk Level": verdict,
            "Domain Status": current_result.get("domain_status", "Not available"),
            "Detection Flags": current_result.get("flags", []),
            "Typo Suggestion": current_result.get("typo_suggestion") or "None",
        }
        st.download_button(
            "Download URL security report (PDF)",
            data=generate_pdf_report(report_data),
            file_name="ScamShieldAI_URL_Report.pdf",
            mime="application/pdf",
            key="url_pdf_report",
        )

    st.divider()
    render_how_it_works()
    st.divider()
    render_scam_types()
    st.divider()
    render_safety_tips()


# -----------------------------------------------------------------------------
# MESSAGE ANALYSIS — EXISTING ML + RULE ENGINE PRESERVED
# -----------------------------------------------------------------------------
elif workspace == "Message Analysis":
    st.markdown('<div class="ss-kicker">MESSAGE INTELLIGENCE</div>', unsafe_allow_html=True)
    st.markdown('<div class="ss-section-title">Check a suspicious message</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="ss-section-copy">Paste an SMS or message to run the existing ML classifier '
        'and scam-pattern rules. Results are shown with the combined risk score.</div>',
        unsafe_allow_html=True,
    )
    # Keep the message workspace as a solid card; the glass treatment is
    # reserved for the main URL scanner panel.
    with st.container(border=True):
        message = st.text_area(
            "Message text",
            placeholder="Paste the message you want to inspect…",
            height=155,
            label_visibility="collapsed",
            key="message_input",
        )
        message_submitted = st.button(
            "Analyse message  →",
            use_container_width=True,
            key="message_analysis_submit",
        )

    if message_submitted:
        if not message.strip():
            st.warning("Enter a message before starting the analysis.")
            st.session_state.message_result = None
        else:
            try:
                with st.spinner("Analysing message signals…"):
                    ml_result = predict_message(message.strip())
                    detected = detect_scam_patterns(message.strip())
                    rule_score = calculate_rule_score(detected)
                    final_score = min(
                        round((0.6 * ml_result["spam_score"]) + (0.4 * rule_score)),
                        100,
                    )
                save_analysis("Message", final_score, risk_level(final_score))
                st.session_state.message_result = {
                    "message": message.strip(),
                    "ml_result": ml_result,
                    "detected": detected,
                    "rule_score": rule_score,
                    "final_score": final_score,
                }
            except Exception as exc:
                st.error(f"Message analysis could not be completed: {exc}")
                st.session_state.message_result = None

    result_data = st.session_state.message_result
    if result_data is not None:
        ml_result = result_data["ml_result"]
        detected = result_data["detected"]
        rule_score = result_data["rule_score"]
        final_score = result_data["final_score"]
        st.divider()
        a, b, c = st.columns(3)
        a.metric("COMBINED RISK", f"{final_score}/100")
        b.metric("ML CLASSIFICATION", str(ml_result["prediction"]).upper())
        c.metric("RULE SCORE", f"{rule_score}/100")
        display_risk(final_score)
        st.subheader("Detection reasons")
        if detected:
            for item in detected:
                st.warning(str(item))
        else:
            st.info("No known scam patterns were detected by the current rules.")
        st.markdown("**Safety note:** Do not share one-time codes, passwords, banking details or personal information in response to unexpected messages.")
        report_data = {
            "Analysis Type": "Message Analysis",
            "Message": result_data["message"],
            "ML Classification": ml_result["prediction"],
            "ML Spam Score": ml_result["spam_score"],
            "Rule-Based Score": rule_score,
            "Combined Risk Score": final_score,
            "Risk Level": risk_level(final_score),
            "Detection Reasons": detected,
        }
        st.download_button(
            "Download message security report (PDF)",
            data=generate_pdf_report(report_data),
            file_name="ScamShieldAI_Message_Report.pdf",
            mime="application/pdf",
            key="message_pdf_report",
        )


# -----------------------------------------------------------------------------
# DASHBOARD — HISTORY + MODEL EVALUATION PRESERVED
# -----------------------------------------------------------------------------
elif workspace == "Dashboard":
    st.markdown('<div class="ss-kicker">SECURITY OVERVIEW</div>', unsafe_allow_html=True)
    st.markdown('<div class="ss-section-title">Your ScamShield dashboard</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="ss-section-copy">Live scan history and offline message-classifier evaluation '
        'are kept separate so the metrics are not confused with URL risk scores.</div>',
        unsafe_allow_html=True,
    )
    render_model_performance()
    st.divider()
    history = load_history()
    if history.empty:
        st.info("No analysis history yet. Run a URL or message check to populate this dashboard.")
    else:
        history["risk_score"] = pd.to_numeric(history["risk_score"], errors="coerce")
        history = history.dropna(subset=["risk_score"])
        if history.empty:
            st.warning("No valid analysis records are available.")
        else:
            total = len(history)
            low = int((history["risk_level"] == "LOW").sum())
            medium = int((history["risk_level"] == "MEDIUM").sum())
            high = int((history["risk_level"] == "HIGH").sum())
            st.subheader("Scan history overview")
            a, b, c, d = st.columns(4)
            a.metric("TOTAL SCANS", total)
            b.metric("LOW RISK", low)
            c.metric("MEDIUM RISK", medium)
            d.metric("HIGH RISK", high)
            st.subheader("Risk distribution")
            risk_counts = history["risk_level"].value_counts().reindex(["LOW", "MEDIUM", "HIGH"], fill_value=0)
            st.bar_chart(risk_counts)
            st.subheader("Analysis type distribution")
            if "analysis_type" in history.columns:
                st.bar_chart(history["analysis_type"].value_counts())
            st.metric("AVERAGE RISK SCORE", f"{history['risk_score'].mean():.2f}/100")
            st.subheader("Recent analysis history")
            recent = history.copy()
            if "timestamp" in recent.columns:
                recent = recent.sort_values("timestamp", ascending=False)
            st.dataframe(recent, use_container_width=True, hide_index=True)
            csv_bytes = history.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download analysis history (CSV)",
                data=csv_bytes,
                file_name="scamshield_analysis_history.csv",
                mime="text/csv",
            )
            if st.button("Clear all analysis history", key="dashboard_clear_history"):
                clear_history()
                st.success("Analysis history cleared.")
                st.rerun()


# -----------------------------------------------------------------------------
# FOOTER
# -----------------------------------------------------------------------------
render_footer()
