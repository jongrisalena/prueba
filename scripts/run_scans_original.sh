#!/bin/bash
# Script original de security scans
echo "Ejecutando security scans..."

echo "1. Bandit (análisis estático Python)..."
bandit -r /app -f html -o /app/reports/bandit_report.html
echo "Bandit terminado"

echo "2. pip-audit (vulnerabilidades dependencias)..."
pip-audit --format json --output /app/reports/pip_audit.json || echo "pip-audit falló, continuando..."
echo "pip-audit terminado"

echo "3. Semgrep (análisis estático)..."
semgrep scan --config auto --json -o /app/reports/semgrep.json --quiet
echo "Semgrep terminado"

echo "4. Trivy (análisis filesystem)..."
trivy filesystem --format json -o /app/reports/trivy_fs.json /app
echo "Trivy terminado"

echo "Todos los scans completados. Reportes en /app/reports/"