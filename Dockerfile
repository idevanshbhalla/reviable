# Part 1: build the screen
FROM node:24-slim AS screen
WORKDIR /web
COPY web/package.json web/package-lock.json ./
RUN npm ci
COPY web ./
RUN npm run build

# Part 2: the app that runs
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/uv
WORKDIR /app
ENV PATH="/app/.venv/bin:$PATH"

COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --no-dev --no-install-project
COPY src src
RUN uv sync --locked --no-dev --no-editable

COPY packs packs
COPY data data
COPY --from=screen /web/dist web/dist

RUN useradd --system reviable
USER reviable
CMD ["uvicorn", "reviable.api.site:site", "--host", "0.0.0.0", "--port", "8000"]