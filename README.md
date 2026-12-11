# GuardHire AI - Fraudulent Job & Internship Detector

**Live Web App:** https://ai-buildfest.onrender.com

A web application that detects potentially fraudulent job and internship postings using a TF-IDF + calibrated `LinearSVC` model combined with rule-based red-flag checks.

## Project Files

- `landing/` & `server.py` — Full web page frontend with text/file upload and `/api/analyze` backend
- `app.py` — Streamlit web interface
- `analyzer.py` — Risk scoring, red-flag regex checks, and suspicious keyword extraction
- `train_model.py` — Model training script (uses `fake_job_postings.csv` locally)
- `fraud_model.pkl` & `feature_weights.pkl` — Pre-trained model artifacts used by the live web app
- `Dockerfile` & `render.yaml` — Docker/Render deployment config for the full web page
- `requirements.txt` — Pinned Python dependencies

## Deploy Full Web Page on Render (Free Public URL)

**Live URL:** https://ai-buildfest.onrender.com

1. Go to [dashboard.render.com](https://dashboard.render.com) and sign in with GitHub.
2. Click **New +** -> **Blueprint** (or **Web Service**) and connect `Srilayan/AI-Buildfest`.
3. Render detects `render.yaml` and `Dockerfile` (Python 3.13, port `8000`, health check `/api/health`) and deploys `server.py`.
4. Once live, anyone can open https://ai-buildfest.onrender.com to paste text or upload files for live fraud scoring.

## Deploy Streamlit UI to Streamlit Community Cloud

1. Create a new GitHub repository (e.g. `guardhire-ai`).
2. Push this folder (`E:\Anti Gravity\AI Buildfest`) to GitHub:
   ```bash
   git remote add origin https://github.com/<your-username>/<your-repo>.git
   git branch -M main
   git push -u origin main
   ```
3. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
4. Click **Create app** (or **New app**), select your repository and branch (`main`), and set **Main file path** to `app.py`.
5. Under **Advanced settings**, choose **Python 3.13** (to match the trained `.pkl` artifacts), then click **Deploy**.
6. Once deployed, Streamlit gives you a public `https://<your-app>.streamlit.app` URL that anyone can open.

## Run Locally

```bash
python -m streamlit run app.py
```
