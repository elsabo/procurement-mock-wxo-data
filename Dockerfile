# CEMEX Procurement Management System - Dockerfile
# Multi-stage: build the Carbon React SPA (frontend/) with Node, then copy
# only the static output into the Python runtime image that serves both the
# SPA and the /api/* JSON API.

# ---- Stage 1: build the frontend ------------------------------------------
# No platform pin needed here — this stage's output is static HTML/CSS/JS.
FROM node:20-slim AS frontend-build
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# ---- Stage 2: Python runtime ------------------------------------------------
# Pin amd64: the IBM Db2 clidriver below is x86_64-only (no arm64 Linux build),
# and Code Engine runs amd64. On Apple Silicon this builds under emulation.
FROM --platform=linux/amd64 python:3.12-slim

# Set working directory
WORKDIR /app

# ibm_db ships its own version-matched DB2 clidriver inside the pip wheel
# (site-packages/clidriver), so no separate ODBC CLI download is needed.
# The bundled driver only needs libxml2 present at runtime on the slim base.
RUN apt-get update && apt-get install -y --no-install-recommends \
    libxml2 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
# app/secrets/ (JWT signing keys) is excluded via .dockerignore — never
# baked into the image. In Code Engine it's delivered at runtime as a
# mounted secret at this same path; see deploy-code-engine.sh.
COPY . .

# Copy the built SPA — app/__init__.py serves this via static_folder +
# a catch-all route for client-side routing (see app/__init__.py).
COPY --from=frontend-build /frontend/dist ./frontend/dist

# Create necessary directories
RUN mkdir -p /app/logs

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV FLASK_APP=run.py
ENV PORT=8080

# Expose port
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8080/health')" || exit 1

# Run the application with Gunicorn
CMD ["gunicorn", "--config", "gunicorn.conf.py", "run:app"]
