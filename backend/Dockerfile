# FastAPI backend image (production). Build context: backend/
# One image, three uses: the API (default command), alembic migrations, and the Directus setup scripts (directus_setup/).
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY requirements.lock.txt .
RUN pip install -r requirements.lock.txt

COPY alembic.ini ./
COPY app ./app
COPY migrations ./migrations
COPY directus_setup ./directus_setup

# not root. /secrets is where the setup tools write generated passwords (a Docker volume in production)
RUN useradd --system --uid 10001 --no-create-home appuser && mkdir /secrets && chown -R appuser /app /secrets
USER appuser

EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=4s --start-period=20s --retries=5 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"

# Behind Caddy / the Docker network only: nothing here is published to the internet.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2", "--proxy-headers"]
