FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN groupadd --gid 10001 appgroup \
    && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin appuser

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY estreat_ndpa_mcp/ ./estreat_ndpa_mcp/

RUN pip install --no-cache-dir . \
    && chown -R 10001:10001 /app

USER 10001:10001
EXPOSE 8765
ENTRYPOINT ["estreat-ndpa-mcp"]
