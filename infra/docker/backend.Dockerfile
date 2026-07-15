FROM python:3.11-slim

WORKDIR /app

# Install only what's needed to build psycopg2/asyncpg
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies (cached layer unless requirements.txt changes)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code and remove any leftover __pycache__ from local dev
COPY src/backend/ .
RUN find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null; exit 0

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]