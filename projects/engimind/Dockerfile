FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
COPY frontend ./frontend
COPY demo_corpus ./demo_corpus
COPY benchmarks ./benchmarks
RUN pip install --no-cache-dir ".[embeddings]"
EXPOSE 8000 8501
CMD ["uvicorn", "engimind.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
