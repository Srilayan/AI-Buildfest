import streamlit as st
from analyzer import analyze_posting

st.set_page_config(
    page_title="GuardHire AI — Fraudulent Job & Internship Detector",
    page_icon=":material/verified_user:",
    layout="wide",
)

FAKE_SAMPLE = (
    "Urgent Hiring! Work from home Data Entry Internship. Earn ₹3,500 daily"
    " with no experience needed. Contact HR on WhatsApp +91-9876543210 or"
    " email hr.hiring2026@gmail.com. Refundable registration fee of ₹499"
    " required for ID creation."
)

GENUINE_SAMPLE = (
    "Biomedical & Software Engineering Intern at Zoho Corporation, Chennai."
    " Requirements: Strong proficiency in C, C++, or Python, problem-solving,"
    " and data structures. 6-month onsite internship with a monthly stipend"
    " of ₹25,000. Apply via our official careers portal."
)


def load_preset(text: str) -> None:
    """Load a preset sample posting and compute its fraud score."""
    st.session_state.job_input = text
    st.session_state.last_result = analyze_posting(text)
    st.session_state.input_notice = ""


def clear_detector() -> None:
    """Reset the detector input and clear any stale analysis results."""
    st.session_state.job_input = ""
    st.session_state.last_result = None
    st.session_state.input_notice = ""


if "job_input" not in st.session_state:
    st.session_state.job_input = FAKE_SAMPLE
if "last_result" not in st.session_state:
    st.session_state.last_result = analyze_posting(FAKE_SAMPLE)
if "last_uploaded_key" not in st.session_state:
    st.session_state.last_uploaded_key = ""
if "input_notice" not in st.session_state:
    st.session_state.input_notice = ""


# Top header bar
with st.container(horizontal=True, vertical_alignment="center"):
    st.badge("GuardHire AI · v1.0", icon=":material/verified_user:", color="gray")
    st.badge("Trained on 17,880+ job postings & local Indian scam signals", color="red")
    st.space("stretch")
    st.link_button(
        "Render web app",
        "https://ai-buildfest.onrender.com",
        icon=":material/open_in_new:",
    )
    st.link_button(
        "GitHub",
        "https://github.com/Srilayan/AI-Buildfest",
        icon=":material/code:",
    )

# Hero headline & evaluation KPI strip
st.title("Spot fraudulent job offers before you ever reply")
st.markdown(
    "GuardHire AI combines a calibrated TF-IDF + LinearSVC model with five"
    " real-time red-flag detectors to score internship and WhatsApp"
    " recruitment scams in seconds."
)

kpi_col1, kpi_col2, kpi_col3 = st.columns(3)
kpi_col1.metric(
    "ROC-AUC score",
    "0.9839",
    border=True,
    height="stretch",
    icon=":material/monitoring:",
)
kpi_col2.metric(
    "Test accuracy",
    "99.0%",
    border=True,
    height="stretch",
    icon=":material/check_circle:",
)
kpi_col3.metric(
    "Red-flag rules",
    "5",
    border=True,
    height="stretch",
    icon=":material/gpp_maybe:",
)

st.space("small")

# Interactive detector card
with st.container(border=True):
    with st.container(horizontal=True, vertical_alignment="center"):
        st.subheader("Live posting detector", icon=":material/radar:")
        st.space("stretch")
        st.button(
            "Fake sample",
            icon=":material/warning:",
            on_click=load_preset,
            args=(FAKE_SAMPLE,),
        )
        st.button(
            "Genuine sample",
            icon=":material/verified:",
            on_click=load_preset,
            args=(GENUINE_SAMPLE,),
        )
        st.button(
            "Clear",
            icon=":material/close:",
            on_click=clear_detector,
        )

    uploaded_file = st.file_uploader(
        "Upload a job posting file (.txt, .md, .csv, .eml, .json)",
        type=["txt", "md", "csv", "eml", "json"],
    )

    if uploaded_file is not None:
        file_key = f"{uploaded_file.name}:{uploaded_file.size}"
        if file_key != st.session_state.last_uploaded_key:
            st.session_state.last_uploaded_key = file_key
            raw_bytes = uploaded_file.getvalue()
            try:
                decoded = raw_bytes.decode("utf-8")
            except UnicodeDecodeError:
                decoded = raw_bytes.decode("latin-1", errors="replace")

            cleaned = decoded.strip()[:50000]
            if cleaned:
                st.session_state.job_input = cleaned
                st.session_state.last_result = analyze_posting(cleaned)
                st.session_state.input_notice = (
                    f"Loaded {uploaded_file.name} ({uploaded_file.size / 1024:.1f} KB)"
                )
            else:
                st.session_state.input_notice = (
                    f"{uploaded_file.name} is empty. Paste job text or upload a non-empty file."
                )

    if st.session_state.input_notice:
        st.caption(st.session_state.input_notice)

    job_input = st.text_area(
        "Job or internship description",
        key="job_input",
        height=170,
        placeholder=(
            "Paste any job description, internship offer, or WhatsApp"
            " recruitment message..."
        ),
    )

    if st.button("Analyze posting", type="primary", icon=":material/search:"):
        if not job_input.strip():
            st.session_state.last_result = None
            st.warning(
                "Please paste a job or internship description or upload a text file first.",
                icon=":material/info:",
            )
        else:
            st.session_state.last_result = analyze_posting(job_input)

    result = st.session_state.last_result
    if result is None:
        st.info(
            "Paste a job or internship description or upload a text file, then"
            " click Analyze posting.",
            icon=":material/info:",
        )
    else:
        res_col1, res_col2, res_col3 = st.columns(3)
        res_col1.metric(
            "Overall fraud risk",
            f"{result['risk_score']}%",
            border=True,
            height="stretch",
        )
        res_col2.metric(
            "Risk classification",
            result["risk_level"],
            border=True,
            height="stretch",
        )
        res_col3.metric(
            "Trained AI model confidence",
            f"{result['ml_confidence']}%",
            border=True,
            height="stretch",
        )

        st.subheader("Detailed explanation", icon=":material/fact_check:")
        if result["triggered_flags"]:
            for flag_name, matched in result["triggered_flags"]:
                st.error(
                    f"Found keywords: `{', '.join(matched)}`",
                    title=flag_name,
                    icon=":material/warning:",
                )
        else:
            st.success(
                "No direct scam red flags detected in the text.",
                icon=":material/check_circle:",
            )

        if result["risk_level"] != "LOW RISK" and result["ml_keywords"]:
            st.info(
                ", ".join([f"`{w}`" for w in result["ml_keywords"]]),
                title="Suspicious words flagged by trained model",
                icon=":material/analytics:",
            )
        else:
            st.caption("Model keyword check: no suspicious keywords flagged.")

st.space("small")

# Secondary sections aligned with the Render web page
tab_arch, tab_compare, tab_notes = st.tabs([
    "Detection architecture",
    "Model vs. manual checks",
    "Engineering notes",
])

with tab_arch:
    arch_cols = st.columns(3, border=True)
    with arch_cols[0]:
        st.markdown("**01 / Calibrated classifier**")
        st.markdown(
            "Vectorizes postings into 15,000 TF-IDF unigrams and bigrams and"
            " scores them with a class-balanced `LinearSVC` wrapped in"
            " `CalibratedClassifierCV` (`0.9839` ROC-AUC)."
        )
    with arch_cols[1]:
        st.markdown("**02 / Five India-specific rules**")
        st.markdown(
            "Detects upfront registration or training kit charges, WhatsApp and"
            " Telegram recruiting, unrealistic daily pay claims, Aadhaar/PAN"
            " requests, and free recruiter email domains."
        )
    with arch_cols[2]:
        st.markdown("**03 / Transparent attribution**")
        st.markdown(
            "Surfaces positive `LinearSVC` keyword weights only on elevated-risk"
            " listings so genuine offers are never labeled with benign words."
        )

with tab_compare:
    st.table(
        [
            {
                "Dimension": "Scoring engine",
                "GuardHire AI": "TF-IDF (15,000 n-grams) + Calibrated LinearSVC",
                "Manual / keyword-only checks": "Subjective reading or brittle single-word filters",
            },
            {
                "Dimension": "Indian scam patterns",
                "GuardHire AI": "15x weighted WhatsApp, Telegram & fee samples",
                "Manual / keyword-only checks": "Misses regional stipend & kit-charge phrasing",
            },
            {
                "Dimension": "Upfront fee detection",
                "GuardHire AI": "Flags registration, kit, deposit & ₹ fee traps",
                "Manual / keyword-only checks": "Often buried inside long WhatsApp forwards",
            },
            {
                "Dimension": "Small-business tolerance",
                "GuardHire AI": "Low-weight email caution avoids false alarms",
                "Manual / keyword-only checks": "Often penalizes valid @gmail.com recruiters",
            },
            {
                "Dimension": "Explainability",
                "GuardHire AI": "Shows triggered rules & flagged scam keywords",
                "Manual / keyword-only checks": "No quantified risk percentage or breakdown",
            },
            {
                "Dimension": "Evaluation accuracy",
                "GuardHire AI": "0.9839 ROC-AUC & 99.0% accuracy (3,627 rows)",
                "Manual / keyword-only checks": "Inconsistent across polished scam templates",
            },
        ],
        border="horizontal",
        width="stretch",
        hide_index=True,
        alt="Comparison of GuardHire AI against manual keyword-only screening",
    )

with tab_notes:
    note_cols = st.columns(3, border=True)
    with note_cols[0]:
        st.markdown("**Hybrid risk formula**")
        st.caption(
            "Blends `ml_prob * 0.75` with severity-weighted regex boosts and a"
            " `45%` minimum floor whenever an upfront fee or sensitive"
            " document request triggers."
        )
    with note_cols[1]:
        st.markdown("**Local sample weighting**")
        st.caption(
            "Repeats curated Indian scam and genuine small-business examples"
            " 15x alongside the 17,880-row Kaggle dataset in `train_model.py`."
        )
    with note_cols[2]:
        st.markdown("**Live deployments**")
        st.caption(
            "Website: https://ai-buildfest.onrender.com · Streamlit Web App:"
            " https://ai-buildfest-ecrob4bah3rxn5mukvczvt.streamlit.app"
        )

st.caption(
    "GuardHire AI · Automated risk scores assist verification; always confirm"
    " offers via official company career portals before sharing documents or"
    " paying fees."
)
