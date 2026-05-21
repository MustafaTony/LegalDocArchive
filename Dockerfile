# =============================================================================
# Dockerfile — LegalDoc Archive
# =============================================================================
# Multi-stage build is not required here (small project), but the image is
# kept lean by using the slim Python base and avoiding dev dependencies.

# ── Base Image ────────────────────────────────────────────────────────────────
FROM python:3.11-slim

# Set working directory inside the container
WORKDIR /app

# ── System Dependencies ───────────────────────────────────────────────────────
# gcc is needed by some optional SQLAlchemy dialects; can be removed if pure SQLite
RUN apt-get update && apt-get install -y --no-install-recommends \
        gcc \
    && rm -rf /var/lib/apt/lists/*

# ── Python Dependencies ───────────────────────────────────────────────────────
# Copy requirements first to leverage Docker layer caching:
# if requirements.txt hasn't changed, this layer is reused on rebuild.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Application Source ────────────────────────────────────────────────────────
COPY . .

# Ensure the uploads folder exists at runtime
RUN mkdir -p static/uploads

# ── Environment ───────────────────────────────────────────────────────────────
ENV FLASK_APP=app.py
ENV FLASK_ENV=production
ENV SECRET_KEY=change-this-in-production

# ── Expose & Run ──────────────────────────────────────────────────────────────
EXPOSE 5000

# Use Python directly (not `flask run`) so the factory function is invoked
CMD ["python", "app.py"]
