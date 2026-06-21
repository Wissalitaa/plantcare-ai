FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# System deps required by psycopg2 / pillow / tensorflow
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev curl \
    && rm -rf /var/lib/apt/lists/*

COPY Backend/requirements.txt /app/requirements.txt
RUN pip install --upgrade pip && pip install -r requirements.txt
# French spaCy model (downloaded at build time, stays local afterwards)
RUN python -m spacy download fr_core_news_sm || true

# Copy backend code and AI scripts/models
COPY Backend /app/Backend
COPY AI /app/AI

WORKDIR /app/Backend

EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && python -m app.seed && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
