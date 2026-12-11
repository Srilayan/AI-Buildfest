import joblib
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

# 1. Load the extracted Kaggle dataset
df = pd.read_csv("fake_job_postings.csv").fillna("")
df["combined_text"] = (
    df["title"]
    + " "
    + df["company_profile"]
    + " "
    + df["description"]
    + " "
    + df["requirements"]
    + " "
    + df["benefits"]
)
base_data = df[["combined_text", "fraudulent"]]

# 2. Add Indian Internship & Part-Time Scam Examples (for better local accuracy)
indian_samples = pd.DataFrame([
    (
        "Urgent hiring data entry work from home earn 3500 daily no"
        " experience needed contact on whatsapp pay 499 registration fee"
        " for id card",
        1,
    ),
    (
        "Guaranteed internship certificate in 7 days pay security deposit"
        " 999 refundable after completion message on telegram",
        1,
    ),
    (
        "Part time mobile typing job earn 25000 per week send aadhar card"
        " and pan card details on whatsapp hr.recruit2026@gmail.com",
        1,
    ),
    (
        "Amazon flipkart part time review task earn 500 per task join"
        " telegram channel instant payout no interview",
        1,
    ),
    (
        "100 percent job placement guarantee pay training fee 2500 upfront"
        " limited seats apply now via personal gmail",
        1,
    ),
    (
        "Online form filling job from mobile earn 4000 daily registration"
        " charge 350 only contact hr on whatsapp",
        1,
    ),
    (
        "Work from home internship earn 15000 weekly training kit charges of"
        " Rs 299 apply before joining message on whatsapp",
        1,
    ),
    (
        "Software Engineering Intern at Zoho Corporation Chennai"
        " proficiency in C C++ Java data structures algorithms 6 month"
        " onsite internship stipend 25000 per month",
        0,
    ),
    (
        "Biomedical Engineering Trainee at Apollo Hospitals Chennai hands on"
        " medical device calibration maintenance patient monitoring"
        " systems apply through official hospital careers portal",
        0,
    ),
    (
        "Python Developer Intern at Infosys Bangalore build REST APIs"
        " knowledge of SQL Git Linux 3 month internship stipend 15000"
        " monthly",
        0,
    ),
    (
        "Frontend Web Development Intern at Freshworks Chennai React"
        " JavaScript HTML CSS collaborative engineering team official"
        " interview process",
        0,
    ),
    (
        "Data Analyst Intern at TCS Coimbatore Python pandas Excel data"
        " visualization degree in engineering or science required",
        0,
    ),
    (
        "Embedded Systems Intern at Bosch Coimbatore C programming"
        " microcontrollers ARM Cortex technical interview and coding test",
        0,
    ),
    (
        "Office Receptionist at ABC Dental Clinic Pune fixed salary Rs 15000"
        " per month onsite front desk appointment scheduling send resume to"
        " abcdental.pune@gmail.com",
        0,
    ),
    (
        "Junior Accountant at Lakshmi Textiles Coimbatore Tally GST billing"
        " and bookkeeping 9:30 AM to 6 PM onsite salary Rs 18000 per month"
        " send resume to lakshmitextiles.cbe@gmail.com",
        0,
    ),
    (
        "Full-stack Developer at Indie Studio Bengaluru React Node.js"
        " PostgreSQL stipend 20000 per month email portfolio to"
        " founders.indiestudio@gmail.com",
        0,
    ),
    (
        "Sales Executive at Sri Murugan Traders Madurai field visits and"
        " billing salary 16000 per month plus petrol allowance contact"
        " murugantraders@gmail.com",
        0,
    ),
], columns=["combined_text", "fraudulent"])

# Repeat local examples so the model gives them strong weight during training
full_data = pd.concat([base_data] + [indian_samples] * 15, ignore_index=True)

X = full_data["combined_text"]
y = full_data["fraudulent"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 3. Train the ML Pipeline (TF-IDF + Calibrated LinearSVC)
base_svm = LinearSVC(class_weight="balanced", C=1.0, random_state=42)
pipeline = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            max_features=15000, ngram_range=(1, 2), stop_words="english"
        ),
    ),
    ("clf", CalibratedClassifierCV(base_svm)),
])

print("Training your AI model... Please wait ~10 seconds.")
pipeline.fit(X_train, y_train)

# 4. Evaluate and Print Scores
y_pred = pipeline.predict(X_test)
y_prob = pipeline.predict_proba(X_test)[:, 1]
print("\n--- MODEL EVALUATION REPORT ---")
print(classification_report(y_test, y_pred))
print(f"ROC-AUC Score: {roc_auc_score(y_test, y_prob):.4f}")

# 5. Save the Trained Model & Suspicious Word Weights
joblib.dump(pipeline, "fraud_model.pkl")

vec = pipeline.named_steps["tfidf"]
svm_weights = LinearSVC(class_weight="balanced", C=1.0, random_state=42).fit(
    vec.transform(X_train), y_train
)
feature_weights = dict(zip(vec.get_feature_names_out(), svm_weights.coef_[0]))
joblib.dump(feature_weights, "feature_weights.pkl")

print(
    "\nSuccess! Saved 'fraud_model.pkl' and 'feature_weights.pkl' in your"
    " folder."
)
