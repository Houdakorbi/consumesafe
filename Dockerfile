# syntax=docker/dockerfile:1
# ---- build stage: install dependencies into an isolated folder ----
FROM python:3.11-slim AS build
WORKDIR /src
COPY requirements.txt .
RUN pip install --no-cache-dir --target=/deps -r requirements.txt

# ---- runtime stage: distroless, no shell, no package manager, non-root ----
FROM gcr.io/distroless/python3-debian12:nonroot
LABEL org.opencontainers.image.title="consumesafe" \
      org.opencontainers.image.description="ConsumeSafe - boycott checker with Tunisian alternatives" \
      org.opencontainers.image.licenses="MIT"
WORKDIR /app
COPY --from=build /deps /deps
COPY app/ ./app/
COPY data/ ./data/
ENV PYTHONPATH=/deps \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["python3", "-m", "gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "--access-logfile", "-", "app.wsgi:app"]
