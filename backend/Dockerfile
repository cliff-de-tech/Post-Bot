FROM python:3.11-slim

WORKDIR /app

# Install system dependencies (needed for some python packages)
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies from the repository-root build context
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create a non-root user for security
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Production Command: Run Alembic migrations, then start Gunicorn with Uvicorn workers
# Use one worker by default on small instances; allow deployment overrides.
# -k uvicorn.workers.UvicornWorker: Use async workers
# Let slow cold starts finish, and honor the host platform's service port.
CMD ["sh", "-c", "cd /app/backend && alembic upgrade head && cd /app && exec gunicorn -w ${GUNICORN_WORKERS:-1} --timeout ${GUNICORN_TIMEOUT:-120} -k uvicorn.workers.UvicornWorker backend.app:app --bind 0.0.0.0:${PORT:-8000}"]
