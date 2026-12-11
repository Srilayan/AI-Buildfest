from pathlib import Path
import re
import joblib

BASE_DIR = Path(__file__).resolve().parent
pipeline = joblib.load(BASE_DIR / "fraud_model.pkl")
feature_weights = joblib.load(BASE_DIR / "feature_weights.pkl")

RED_FLAG_PATTERNS = {
    "Upfront Payment / Fee Request": (
        r"(?:registration|training|kit|training kit|joining|onboarding|"
        r"application|verification|id card|processing|security|refundable)"
        r"\s+(?:fees|fee|charges|charge|deposit)"
        r"|(?:pay|deposit|send|transfer)\s+(?:rs\.?|inr|₹)\s*\d+"
        r"|(?:fees|fee|charges|charge|deposit)\s+(?:of\s+)?(?:rs\.?|inr|₹)\s*\d+"
        r"|pay\s+(?:rs\.?|₹)"
    ),
    "Unverified Messaging App Recruitment": (
        r"(whatsapp|telegram|dm us|message on insta|wa\.me|t\.me)"
    ),
    "Unrealistic Salary / Easy Money Claims": (
        r"(earn daily|earn per day|no experience needed|guaranteed job|100%"
        r" placement|part time earn|instant payout)"
    ),
    "Sensitive Personal Document Request": (
        r"(aadhar|aadhaar|pan card|bank account details|otp|upi pin)"
    ),
    "Free / Non-Corporate Recruiter Email": (
        r"(@gmail\.com|@yahoo\.com|@hotmail\.com|@outlook\.com)"
    ),
}

RULE_WEIGHTS = {
    "Upfront Payment / Fee Request": 0.25,
    "Sensitive Personal Document Request": 0.25,
    "Unrealistic Salary / Easy Money Claims": 0.18,
    "Unverified Messaging App Recruitment": 0.15,
}

BENIGN_JOB_TERMS = {
    "apply",
    "company",
    "email",
    "engineering",
    "entry",
    "experience",
    "full",
    "hiring",
    "insurance",
    "intern",
    "internship",
    "job",
    "jobs",
    "message",
    "monthly",
    "needed",
    "office",
    "official",
    "portal",
    "requirements",
    "resume",
    "role",
    "salary",
    "scalable",
    "send",
    "skills",
    "stipend",
    "team",
    "time",
    "work",
}


def analyze_posting(text: str):
    ml_prob = float(pipeline.predict_proba([text])[0][1])

    triggered_flags = []
    for label, pattern in RED_FLAG_PATTERNS.items():
        matches = re.findall(pattern, text.lower())
        if matches:
            triggered_flags.append((label, list(set(matches))))

    other_flag_count = sum(
        1
        for label, _ in triggered_flags
        if label != "Free / Non-Corporate Recruiter Email"
    )

    rule_boost = 0.0
    for label, _ in triggered_flags:
        if label == "Free / Non-Corporate Recruiter Email":
            rule_boost += 0.12 if other_flag_count > 0 else 0.04
        else:
            rule_boost += RULE_WEIGHTS.get(label, 0.15)
    rule_boost = min(rule_boost, 0.55)

    final_risk = min(ml_prob * 0.75 + rule_boost, 0.99)

    critical_flags = {
        "Upfront Payment / Fee Request",
        "Sensitive Personal Document Request",
    }
    if any(label in critical_flags for label, _ in triggered_flags):
        final_risk = max(final_risk, 0.45)

    if final_risk >= 0.65:
        risk_level = "HIGH RISK"
    elif final_risk >= 0.35:
        risk_level = "MEDIUM RISK"
    else:
        risk_level = "LOW RISK"

    if risk_level == "LOW RISK":
        ml_keywords = []
    else:
        words = re.findall(r"\b[a-z]{3,}\b", text.lower())
        word_scores = {
            w: feature_weights[w]
            for w in set(words)
            if w in feature_weights
            and w not in BENIGN_JOB_TERMS
            and feature_weights[w] > 0.65
        }
        top_suspicious_terms = sorted(
            word_scores.items(), key=lambda x: x[1], reverse=True
        )[:6]
        ml_keywords = [term[0] for term in top_suspicious_terms]

    return {
        "risk_score": round(final_risk * 100, 1),
        "ml_confidence": round(ml_prob * 100, 1),
        "risk_level": risk_level,
        "triggered_flags": triggered_flags,
        "ml_keywords": ml_keywords,
    }
