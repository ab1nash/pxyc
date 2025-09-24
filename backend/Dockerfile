# Stage 1: Build stage to install dependencies
FROM python:3.10-slim as builder

WORKDIR /app

# Using pip instead of poetry for simplicity in the container
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /app/wheels -r requirements.txt


# Stage 2: Final production image
FROM python:3.10-slim

WORKDIR /app

# Copy dependencies from builder
COPY --from=builder /app/wheels /wheels
COPY --from=builder /app/requirements.txt .
RUN pip install --no-cache /wheels/*

# Copy application code
COPY . .

# Set the PORT environment variable (Cloud Run's requirement)
ENV PORT 8080

# Run database migrations and start the application using gunicorn
# Gunicorn is a production-grade WSGI server. Uvicorn is used for ASGI apps like FastAPI.
# The command assumes your FastAPI app instance is named `app` in the `main.py` file.
CMD ["sh", "-c", "alembic upgrade head && python init_db.py && gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app --bind 0.0.0.0:$PORT"]
