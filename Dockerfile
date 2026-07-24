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

# Table creation happens automatically inside create_app() on startup.
# shell form (sh -c) is required so $PORT is expanded at container start,
# not baked in at build time.
CMD ["sh", "-c", "gunicorn -b 0.0.0.0:$PORT run:app --workers 2 --timeout 60"]
