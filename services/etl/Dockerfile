FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY services/etl/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY services/etl /app

CMD ["python", "-m", "prefect.cli", "flow", "run", "flows/prefect_flow.py:main_etl_flow"]
