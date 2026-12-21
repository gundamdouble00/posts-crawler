FROM debian:bookworm-slim

ENV UV_PYTHON_INSTALL_DIR=/opt/uv-python \
    UV_PROJECT_ENVIRONMENT=/app/.venv \
    PATH="/app/.venv/bin:$PATH"

RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/

WORKDIR /app

RUN uv python install 3.14t && uv venv --python 3.14t /app/.venv

COPY requirements.txt .
RUN uv pip install -r requirements.txt

COPY . .

CMD ["python", "main.py"]
