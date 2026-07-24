# Astro Quiz - production image
FROM python:3.12-slim

# Install uv (fast Python package manager) by copying its static binary
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Install system deps needed to build psycopg2-binary's dependencies at runtime
# (psycopg2-binary ships prebuilt wheels, but libpq is still needed at runtime)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency files first so Docker can cache this layer
# (this layer only rebuilds when pyproject.toml/uv.lock actually change)
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

# Now copy the rest of the application code
COPY . .

# Make the virtual environment's binaries available directly
ENV PATH="/app/.venv/bin:$PATH"

# Render sets $PORT at runtime; default to 5000 for local docker run/testing
ENV PORT=5000
EXPOSE 5000

# Table creation and bootstrap happen automatically inside create_app() on startup.
# We honor Render's own $WEB_CONCURRENCY (it tells us "1" on the free tier) rather
# than hardcoding worker count - running more workers than available CPU also
# creates a startup race between workers both trying to seed the DB at once.
# shell form (sh -c) is required so env vars are expanded at container start.
CMD ["sh", "-c", "gunicorn -b 0.0.0.0:$PORT run:app --workers ${WEB_CONCURRENCY:-1} --timeout 60"]