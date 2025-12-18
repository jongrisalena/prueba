# syntax=docker/dockerfile:1
FROM python:3.12-slim

RUN useradd -m appuser

WORKDIR /app

# 1. PRIMERO: Dependencias del sistema
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        curl \
        ca-certificates \
        build-essential \
        postgresql-client && \
    rm -rf /var/lib/apt/lists/*

# 2. SEGUNDO: Instalar Trivy (ANTES de Python para separar)
RUN curl -sL "https://get.trivy.dev/trivy?type=tar.gz&version=0.68.1&os=linux&arch=amd64" | \
    tar -xz -C /usr/local/bin trivy

# 3. TERCERO: Python y pip
COPY requirements.txt .
RUN python -m pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 4. CUARTO: Copiar aplicación
COPY app ./app
COPY scripts ./scripts
COPY reports ./reports

# 5. Crear directorios
RUN mkdir -p /app/logs && \
    chown -R appuser:appuser /app && \
    chmod 755 /app/logs

ENV PORT=8000
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

USER appuser

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]