
FROM python:3.11.9-slim-bookworm

# Python runtime configuration
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1

# Install required Linux system libraries
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgles2 \
    libegl1 \
    libgl1 \
    libglib2.0-0 \
    libgomp1 \
    libportaudio2 \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Set application directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .

RUN python -m pip install -r requirements.txt

# Copy application source code
COPY . .

# Download and verify the MediaPipe model
RUN python scripts/download_model.py

# Verify MediaPipe compatibility
RUN python scripts/check_mediapipe.py

# Configure a non-root application user
RUN useradd --create-home appuser \
    && chown -R appuser:appuser /app

USER appuser

# Configure Gradio
ENV APP_ENV=production
ENV APP_HOST=0.0.0.0
ENV PORT=10000
ENV GRADIO_ANALYTICS_ENABLED=False

EXPOSE 10000

# Start the application
CMD ["python", "app.py"]
