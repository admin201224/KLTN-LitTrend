FROM python:3.12-slim

WORKDIR /app

# Install system dependencies (curl needed for Qdrant healthcheck)
RUN apt-get update && apt-get install -y \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Copy dependency files first for better Docker layer caching
COPY pyproject.toml uv.lock ./

# Install dependencies (cached unless pyproject.toml/uv.lock change)
RUN uv sync --frozen --no-dev

# Copy backend code (changes more often than deps)
COPY backend/ ./backend/

# Copy data directory (seed data, demo files)
COPY data/ ./data/

# Copy remaining config files
COPY .env.example ./

# Expose the port
EXPOSE 8000

# Pre-download the SentenceTransformer model during build
# so first request doesn't have a ~30s delay
RUN uv run python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

# Run the application with optimized settings
CMD ["uv", "run", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "--timeout-keep-alive", "120"]
