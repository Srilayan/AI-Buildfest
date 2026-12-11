FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY analyzer.py server.py fraud_model.pkl feature_weights.pkl ./
COPY landing ./landing

RUN useradd -m -u 10001 appuser && chown -R appuser:appuser /app
USER 10001

EXPOSE 8000

CMD ["python", "server.py"]
