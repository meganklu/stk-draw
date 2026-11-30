# Container image for deploying stk-draw to Google Cloud Run.
# Build and deploy from the repository root:
#   just deploy
# (the justfile holds the CPU, memory and instance-count settings)

FROM python:3.13-slim

# uv installs the exact versions pinned in uv.lock
COPY --from=ghcr.io/astral-sh/uv:0.12.18 /uv /uvx /bin/

ENV PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/app/.venv \
    PATH="/app/.venv/bin:$PATH"

# Shared libraries needed by the VTK (PyVista) and RDKit wheels, and g++
# to compile parmed (a dash-bio dependency with no Python 3.13 wheel)
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        g++ libgl1 libglib2.0-0 libx11-6 libxext6 libxrender1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install dependencies first so this layer is cached between code changes
COPY pyproject.toml uv.lock README.rst ./
RUN uv sync --frozen --no-dev --no-install-project

# Copy the code and install the project itself
# (the footer reads the version from the installed stk-draw package)
COPY src ./src
RUN uv sync --frozen --no-dev

# Run as a non-root user
RUN groupadd -r app && useradd -r -g app app \
    && chown -R app:app /app
USER app

# app.py imports its modules relative to its own folder
WORKDIR /app/src/stk_draw

# Cloud Run sets $PORT (8080 by default). Two workers with 4 threads each
# handle 8 requests at once, matching the service's --concurrency 8.
# Each worker uses ~420 MB, so add memory before raising GUNICORN_WORKERS.
# Both can be changed without a rebuild: gcloud run services update
# stk-draw --update-env-vars GUNICORN_WORKERS=3
ENV GUNICORN_WORKERS=2 \
    GUNICORN_THREADS=4
CMD exec gunicorn --bind :${PORT:-8080} --log-level info \
    --workers ${GUNICORN_WORKERS} --threads ${GUNICORN_THREADS} \
    --timeout 0 app:server
