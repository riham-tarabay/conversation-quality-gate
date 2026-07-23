FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt README.md ./
COPY src ./src
COPY golden_sets ./golden_sets
ENV PYTHONPATH=/app/src
RUN useradd --create-home appuser && mkdir -p /app/data && chown -R appuser:appuser /app
USER appuser
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=2)" || exit 1
CMD ["python", "-m", "conversation_quality_gate.api"]
