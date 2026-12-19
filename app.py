
import streamlit as st

from src.text_detector import predict_message
from src.rule_engine import detect_scam_patterns, calculate_rule_score
from src.url_analyzer import analyze_url


# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="ScamShield AI",
    page_icon="🛡️",
    layout="wide"
)


# --------------------------------
# APPLICATION HEADER
# --------------------------------

st.title("🛡️ ScamShield AI")
st.subheader("AI-Powered Scam Message and URL Detection")

st.write(
    "Analyse suspicious messages and website links "
    "to identify potential scam indicators."
)

st.divider()


# --------------------------------
# ANALYSIS MODE
# --------------------------------

analysis_mode = st.radio(
    "Choose Analysis Type:",
    ["Message Analysis", "URL Analysis"],
    horizontal=True
)


# ================================================
# MESSAGE ANALYSIS
# ================================================

if analysis_mode == "Message Analysis":

    st.header("📩 Message Scam Detection")

    message = st.text_area(
        "Enter your message:",
        placeholder="Paste your suspicious SMS or message here...",
        height=150
    )

    if st.button("Analyse Message", type="primary"):

        if message.strip():

            # Machine Learning Prediction
            ml_result = predict_message(message.strip())

            ml_score = ml_result["spam_score"]

            # Rule-Based Detection
            detected = detect_scam_patterns(message.strip())

            rule_score = calculate_rule_score(detected)

            # Combined Risk Score
            final_score = round(
                (0.6 * ml_score) + (0.4 * rule_score)
            )

            final_score = min(final_score, 100)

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

            # Risk Level
            st.subheader("Risk Assessment")

            if final_score >= 60:

                st.error("🚨 HIGH RISK")

                st.write(
                    "This message contains several suspicious indicators. "
                    "Do not click links or share personal information."
                )

            elif final_score >= 30:

                st.warning("⚠️ MEDIUM RISK")

                st.write(
                    "This message contains some suspicious characteristics. "
                    "Verify the sender through an official channel."
                )

            else:

                st.success("✅ LOW RISK INDICATORS")

                st.write(
                    "The system found relatively few suspicious indicators. "
                    "This does not guarantee that the message is genuine."
                )

            # Detection Reasons
            st.subheader("🔍 Detection Reasons")

            if detected:

                for item in detected:
                    st.warning(f"• {item}")

            else:

                st.info(
                    "No known scam patterns were detected by the rule engine."
                )

            # Recommendation
            st.subheader("💡 Safety Recommendation")

            st.write(
                "Never share OTPs, passwords, banking details, "
                "or personal information in response to an unexpected message."
            )

        else:

            st.warning("Please enter a message before analysing.")


# ================================================
# URL ANALYSIS
# ================================================

elif analysis_mode == "URL Analysis":

    st.header("🔗 Suspicious URL Detection")

    url = st.text_input(
        "Enter website URL:",
        placeholder="https://example.com"
    )

    if st.button("Analyse URL", type="primary"):

        if url.strip():

            # URL Analysis
            result = analyze_url(url.strip())

            st.divider()

            st.header("📊 URL Analysis Results")

            st.metric(
                "URL Risk Score",
                f"{result['score']}/100"
            )

            # URL Validity
            if not result["valid"]:

                st.error("❌ Invalid or unsupported URL.")

            elif result["score"] >= 60:

                st.error("🚨 HIGH RISK INDICATORS")

                st.write(
                    "This URL contains multiple suspicious characteristics. "
                    "Avoid opening it until it has been independently verified."
                )

            elif result["score"] >= 30:

                st.warning("⚠️ MEDIUM RISK INDICATORS")

                st.write(
                    "This URL contains some suspicious characteristics. "
                    "Verify the website before interacting with it."
                )

            else:

                st.success("✅ LOW RISK INDICATORS")

                st.write(
                    "Few suspicious URL characteristics were detected. "
                    "This does not confirm that the website is safe."
                )

            # Detection Reasons
            st.subheader("🔍 Detection Reasons")

            if result["flags"]:

                for flag in result["flags"]:
                    st.warning(f"• {flag}")

            else:

                st.info(
                    "No suspicious URL characteristics were detected."
                )

            # Safety Recommendation
            st.subheader("💡 Safety Recommendation")

            st.write(
                "Do not enter passwords, OTPs, or banking information "
                "on unfamiliar websites. Check the domain independently."
            )

            st.caption(
                "Note: This URL analyser uses preliminary heuristic rules. "
                "It does not verify website reputation or guarantee safety."
            )

        else:

            st.warning("Please enter a URL before analysing.")


# --------------------------------
# FOOTER
# --------------------------------

st.divider()

st.caption(
    "ScamShield AI | Educational Project | "
    "AI + Rule-Based Scam Detection"
)
