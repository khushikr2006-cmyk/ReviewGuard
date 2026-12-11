# Use lightweight Python 3.11 image
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY . .

# Pre-train or verify model artifact during build
RUN python train_model.py || true

# Expose default port
EXPOSE 5000

ENV PORT=5000
ENV FLASK_ENV=production

# Run with Gunicorn WSGI server
CMD exec gunicorn --bind 0.0.0.0:$PORT app:app --workers 2 --threads 4 --timeout 120
