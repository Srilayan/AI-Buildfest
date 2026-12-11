from analyzer import analyze_posting
import streamlit as st

st.set_page_config(
    page_title="GuardHire AI - Scam Job Detector", page_icon="🛡️", layout="wide"
)

st.title("🛡️ GuardHire AI: Fraudulent Job & Internship Detector")
st.markdown(
    "Paste any job description, internship offer, or WhatsApp recruitment"
    " message below to check if it is safe."
)

col1, col2 = st.columns(2)
if "sample_text" not in st.session_state:
    st.session_state.sample_text = ""

if col1.button("🚨 Load Fake Internship Sample"):
    st.session_state.sample_text = (
        "Urgent Hiring! Work from home Data Entry Internship. Earn ₹3,500 daily"
        " with no experience needed. Contact HR on WhatsApp +91-9876543210 or"
        " email hr.hiring2026@gmail.com. Refundable registration fee of ₹499"
        " required for ID creation."
    )

if col2.button("✅ Load Genuine Internship Sample"):
    st.session_state.sample_text = (
        "Biomedical & Software Engineering Intern at Zoho Corporation, Chennai."
        " Requirements: Strong proficiency in C, C++, or Python, problem-solving,"
        " and data structures. 6-month onsite internship with a monthly stipend"
        " of ₹25,000. Apply via our official careers portal."
    )

job_input = st.text_area(
    "Job / Internship Description",
    value=st.session_state.sample_text,
    height=180,
)

if st.button("🔍 Analyze Posting", type="primary"):
    if not job_input.strip():
        st.warning("Please paste a job or internship description first.")
    else:
        result = analyze_posting(job_input)

        st.divider()
        m1, m2, m3 = st.columns(3)
        m1.metric("Overall Fraud Risk", f"{result['risk_score']}%")
        m2.metric("Risk Classification", result["risk_level"])
        m3.metric("Trained AI Model Confidence", f"{result['ml_confidence']}%")

        st.subheader("Detailed Explanation")
        if result["triggered_flags"]:
            for flag_name, matched in result["triggered_flags"]:
                st.error(
                    f"🚩 **{flag_name}** — Found keywords: `{', '.join(matched)}`"
                )
        else:
            st.success("✅ No direct scam red flags detected in the text.")

        if result["ml_keywords"]:
            st.info(
                "**Suspicious Words Flagged by Trained Model:** "
                + ", ".join([f"`{w}`" for w in result["ml_keywords"]])
            )
