FROM python:3.13-slim

WORKDIR /code

# Install deps first (separate layer) so Docker's build cache is reused
# on every rebuild where only application code changed, not dependencies.
# pip needs *some* app/ directory to satisfy pyproject.toml's
# packages = ["app"] before it will install - stub it here, then
# overwrite with the real source. This keeps the layer's cache key tied
# to pyproject.toml alone, so editing application code won't bust it.
COPY pyproject.toml .
RUN mkdir app && touch app/__init__.py && \
    pip install --no-cache-dir -e .

COPY ./app ./app

# We'll wire this into Docker Compose's own healthcheck too, but declaring
# it here means `docker ps` shows container health even run standalone.
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/v1/health')" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
