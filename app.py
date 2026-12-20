
import streamlit as st
import pandas as pd

from src.history import clear_history, load_history, save_analysis
from src.rule_engine import calculate_rule_score, detect_scam_patterns
from src.text_detector import predict_message
from src.url_analyzer import analyze_url


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="ScamShield AI",
    page_icon="🛡️",
    layout="wide",
)

st.title("🛡️ ScamShield AI")
st.subheader("AI-Powered Scam Message and URL Detection")

st.write(
    "Analyse suspicious messages and website links "
    "to identify potential scam indicators."
)

st.divider()


# ==========================================
# RISK FUNCTIONS
# ==========================================

def risk_level(score):
    if score >= 60:
        return "HIGH"
    if score >= 30:
        return "MEDIUM"
    return "LOW"


def display_risk(score):

    level = risk_level(score)

    if level == "HIGH":
        st.error("🚨 HIGH RISK")
        st.write(
            "This result contains several suspicious indicators. "
            "Avoid clicking links or sharing personal information."
        )

    elif level == "MEDIUM":
        st.warning("⚠️ MEDIUM RISK")
        st.write(
            "Some suspicious characteristics were found. "
            "Verify through an official channel."
        )

    else:
        st.success("✅ LOW RISK")
        st.write(
            "Few suspicious indicators were found. "
            "This does not guarantee that the input is genuine."
        )


# ==========================================
# VIRUSTOTAL THREAT INTELLIGENCE DISPLAY
# ==========================================

def display_virustotal(vt):

    st.subheader("🛡️ VIRUSTOTAL THREAT INTELLIGENCE")

    if not isinstance(vt, dict):
        st.warning("VirusTotal information is unavailable.")
        return

    if not vt.get("enabled"):
        st.warning("VirusTotal API is not configured.")
        st.info(vt.get("message", "API unavailable."))
        return

    status = vt.get("status", "Unknown")

    if status == "Report Found":

        verdict = vt.get("verdict", "UNKNOWN")

        if verdict == "MALICIOUS":
            st.error("🚨 VIRUSTOTAL VERDICT: MALICIOUS")

        elif verdict == "SUSPICIOUS":
            st.warning("⚠️ VIRUSTOTAL VERDICT: SUSPICIOUS")

        elif verdict == "NO DETECTIONS":
            st.success("✅ VIRUSTOTAL VERDICT: NO DETECTIONS")

        else:
            st.info("VirusTotal verdict: UNKNOWN")

        st.caption(vt.get("message", ""))

        stats = vt.get("stats", {})

        if not isinstance(stats, dict):
            stats = {}

        malicious = stats.get(
            "malicious", vt.get("malicious", 0)
        )

        suspicious = stats.get(
            "suspicious", vt.get("suspicious", 0)
        )

        harmless = stats.get(
            "harmless", vt.get("harmless", 0)
        )

        undetected = stats.get(
            "undetected", vt.get("undetected", 0)
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("MALICIOUS", malicious)
        col2.metric("SUSPICIOUS", suspicious)
        col3.metric("HARMLESS", harmless)
        col4.metric("UNDETECTED", undetected)

    else:
        st.info(f"VirusTotal status: {status}")
        st.caption(
            vt.get(
                "message",
                "No existing VirusTotal report is available."
            )
        )


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.header("📜 Analysis History")

    history = load_history()

    if history.empty:

        st.caption("No analyses saved yet.")

    else:

        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )

    if st.button(
        "Clear History",
        use_container_width=True
    ):

        clear_history()
        st.rerun()


# ==========================================
# NAVIGATION
# ==========================================

analysis_mode = st.radio(
    "Choose Section:",
    [
        "Message Analysis",
        "URL Analysis",
        "Dashboard"
    ],
    horizontal=True,
)


# ==========================================
# MESSAGE ANALYSIS
# ==========================================

if analysis_mode == "Message Analysis":

    st.header("📩 Message Scam Detection")

    message = st.text_area(
        "Enter your message:",
        placeholder="Paste your suspicious SMS or message here...",
        height=150,
    )

    if st.button(
        "Analyse Message",
        type="primary"
    ):

        if not message.strip():

            st.warning("Please enter a message before analysing.")

        else:

            ml_result = predict_message(message.strip())

            detected = detect_scam_patterns(message.strip())

            rule_score = calculate_rule_score(detected)

            final_score = min(
                round(
                    (0.6 * ml_result["spam_score"])
                    + (0.4 * rule_score)
                ),
                100,
            )

            save_analysis(
                "Message",
                final_score,
                risk_level(final_score)
            )

            st.divider()

            st.header("📊 Message Analysis Results")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Combined Risk Score",
                f"{final_score}/100"
            )

            col2.metric(
                "ML Classification",
                ml_result["prediction"].upper()
            )

            col3.metric(
                "Rule-Based Score",
                f"{rule_score}/100"
            )

            st.subheader("Risk Assessment")

            display_risk(final_score)

            st.subheader("🔍 Detection Reasons")

            if detected:

                for item in detected:
                    st.warning(f"• {item}")

            else:

                st.info(
                    "No known scam patterns were detected "
                    "by the rule engine."
                )

            st.subheader("💡 Safety Recommendation")

            st.write(
                "Never share OTPs, passwords, banking details, "
                "or personal information in response to an unexpected message."
            )


# ==========================================
# URL ANALYSIS
# ==========================================

elif analysis_mode == "URL Analysis":

    st.header("🔗 URL THREAT INSPECTION")

    st.caption(
        "SUSPICIOUS WEBSITE AND DOMAIN ANALYSIS"
    )

    url = st.text_input(
        "Enter website URL:",
        placeholder="https://example.com",
        key="url_input"
    )

    if st.button(
        "🔍 ANALYSE URL",
        type="primary"
    ):

        if not url.strip():

            st.warning("Please enter a URL.")

        else:

            result = analyze_url(url.strip())

            st.divider()

            st.header("📊 URL Analysis Results")

            if not result["valid"]:

                st.error("❌ Invalid URL or IP address!")

                st.warning(
                    "Please check your URL/IP address "
                    "and enter a valid one."
                )

            else:

                # URL RISK SCORE

                st.metric(
                    "URL Risk Score",
                    f"{result['score']}/100"
                )

                # DOMAIN VERIFICATION

                st.subheader("🌐 Domain Verification")

                domain_status = result["domain_status"]

                if domain_status == "Found":

                    st.success(
                        "Domain successfully resolved through DNS."
                    )

                elif domain_status == "Not Found":

                    st.error(
                        "Domain could not be found through DNS."
                    )

                elif domain_status == "IP Address - DNS Not Applicable":

                    st.warning(
                        "IP address detected. DNS domain verification "
                        "is not applicable."
                    )

                else:

                    st.warning(
                        f"Domain verification: {domain_status}"
                    )

                # TYPO SUGGESTION

                if result.get("typo_suggestion"):

                    st.warning(
                        "⚠️ Possible domain typo detected! "
                        f"Did you mean: {result['typo_suggestion']}?"
                    )

                # RISK ASSESSMENT

                st.subheader("Risk Assessment")

                display_risk(result["score"])

                # DETECTION REASONS

                st.subheader("🔍 Detection Reasons")

                if result.get("flags"):

                    for flag in result["flags"]:
                        st.warning(f"• {flag}")

                else:

                    st.info(
                        "No suspicious URL characteristics detected."
                    )

                # VIRUSTOTAL

                virustotal_result = result.get("virustotal", {})

                display_virustotal(virustotal_result)

                # SAFETY RECOMMENDATION

                st.subheader("💡 Safety Recommendation")

                st.write(
                    "Never share passwords, OTPs, or banking "
                    "information on unfamiliar websites."
                )

                st.caption(
                    "This analyser uses preliminary heuristic rules "
                    "and VirusTotal intelligence when available. "
                    "No detection does not guarantee website safety."
                )

                # SAVE ANALYSIS

                save_analysis(
                    "URL",
                    result["score"],
                    risk_level(result["score"])
                )


# ==========================================
# MAIN DASHBOARD
# ==========================================

elif analysis_mode == "Dashboard":

    st.header("📊 ScamShield AI Dashboard")

    history = load_history()

    if history.empty:

        st.info(
            "No analysis data available yet. "
            "Analyse an SMS or URL to generate dashboard statistics."
        )

    else:

        # ENSURE SCORES ARE NUMERIC

        history["risk_score"] = pd.to_numeric(
            history["risk_score"],
            errors="coerce"
        )

        history = history.dropna(
            subset=["risk_score"]
        )

        # SUMMARY METRICS

        total = len(history)

        low = len(
            history[history["risk_level"] == "LOW"]
        )

        medium = len(
            history[history["risk_level"] == "MEDIUM"]
        )

        high = len(
            history[history["risk_level"] == "HIGH"]
        )

        st.subheader("📈 Overall Statistics")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Analyses", total)
        col2.metric("Low Risk", low)
        col3.metric("Medium Risk", medium)
        col4.metric("High Risk", high)

        st.divider()

        # RISK DISTRIBUTION

        st.subheader("🚨 Risk Distribution")

        risk_counts = (
            history["risk_level"]
            .value_counts()
            .reindex(
                ["LOW", "MEDIUM", "HIGH"],
                fill_value=0
            )
        )

        st.bar_chart(risk_counts)

        # ANALYSIS TYPE

        st.subheader("🔍 Analysis Type Distribution")

        type_counts = history["analysis_type"].value_counts()

        st.bar_chart(type_counts)

        st.divider()

        # AVERAGE RISK SCORE

        st.subheader("📊 Average Risk Score")

        average_score = history["risk_score"].mean()

        st.metric(
            "Average Risk Score",
            f"{average_score:.2f}/100"
        )

        # RECENT HISTORY

        st.subheader("📜 Recent Analysis History")

        recent_history = history.copy()

        if "timestamp" in recent_history.columns:

            recent_history = recent_history.sort_values(
                "timestamp",
                ascending=False
            )

        st.dataframe(
            recent_history,
            use_container_width=True,
            hide_index=True
        )

        # DOWNLOAD HISTORY

        csv_data = history.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="📥 Download Analysis History",
            data=csv_data,
            file_name="scamshield_analysis_history.csv",
            mime="text/csv"
        )

        st.divider()

        # CLEAR HISTORY

        if st.button(
            "🗑️ Clear All Analysis History",
            type="secondary"
        ):

            clear_history()

            st.success(
                "Analysis history cleared successfully!"
            )

            st.rerun()
