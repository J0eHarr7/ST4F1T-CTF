FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    default-libmysqlclient-dev \
    pkg-config \
    netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Create necessary directories and set permissions
RUN mkdir -p /app/media/resumes /app/staticfiles && \
    chmod +x /app/entrypoint.sh && \
    chmod -R 755 /app/media /app/staticfiles

# Create a non-root user for running the application
RUN adduser --disabled-password --gecos '' django-user && \
    chown -R django-user:django-user /app

USER django-user

ENTRYPOINT ["/app/entrypoint.sh"]