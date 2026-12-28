FROM python:3.13-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

COPY requirements-docker.txt .

RUN pip install --no-cache-dir -r requirements-docker.txt

COPY app ./app
COPY config.yaml .
COPY simulate_attack.py .
COPY docker_start.py .
COPY tests ./tests
COPY pytest.ini .

RUN mkdir -p data/sandbox \
    data/quarantine \
    data/reports \
    logs

RUN groupadd --system rdrs && \
    useradd --system --gid rdrs rdrs && \
    chown -R rdrs:rdrs /app

USER rdrs

EXPOSE 8000

CMD ["python", "docker_start.py"]