FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY services/model-train/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY services/model-train /app

CMD ["python", "src/train.py"]
