from pathlib import Path
import re
import joblib

BASE_DIR = Path(__file__).resolve().parent
pipeline = joblib.load(BASE_DIR / "fraud_model.pkl")
feature_weights = joblib.load(BASE_DIR / "feature_weights.pkl")

RED_FLAG_PATTERNS = {
    "Upfront Payment / Fee Request": (
        r"(registration fee|registration charge|security deposit|pay rs|pay"
        r" ₹|training fee|refundable deposit|processing fee)"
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


def analyze_posting(text: str):
    ml_prob = pipeline.predict_proba([text])[0][1]

    triggered_flags = []
    for label, pattern in RED_FLAG_PATTERNS.items():
        matches = re.findall(pattern, text.lower())
        if matches:
            triggered_flags.append((label, list(set(matches))))

    words = re.findall(r"\b[a-z]{3,}\b", text.lower())
    word_scores = {
        w: feature_weights[w]
        for w in set(words)
        if w in feature_weights and feature_weights[w] > 0.5
    }
    top_suspicious_terms = sorted(
        word_scores.items(), key=lambda x: x[1], reverse=True
    )[:6]

    rule_boost = min(len(triggered_flags) * 0.15, 0.45)
    final_risk = min(ml_prob * 0.75 + rule_boost, 0.99)

    if final_risk >= 0.65:
        risk_level = "HIGH RISK"
    elif final_risk >= 0.35:
        risk_level = "MEDIUM RISK"
    else:
        risk_level = "LOW RISK"

    return {
        "risk_score": round(final_risk * 100, 1),
        "ml_confidence": round(ml_prob * 100, 1),
        "risk_level": risk_level,
        "triggered_flags": triggered_flags,
        "ml_keywords": [term[0] for term in top_suspicious_terms],
    }
