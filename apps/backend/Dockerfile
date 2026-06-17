FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY pyproject.toml README.md ./
COPY app ./app
COPY scripts ./scripts
COPY migrations ./migrations
COPY database ./database

RUN pip install --no-cache-dir .

EXPOSE 8000

CMD ["sh", "-c", "python scripts/init_database.py && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
