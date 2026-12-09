FROM python:3.12-slim AS build

ENV PATH="/opt/venv/bin:$PATH"
RUN python -m venv /opt/venv
WORKDIR /build
COPY pyproject.toml ./
RUN python -c 'import subprocess, sys, tomllib; deps = tomllib.load(open("pyproject.toml", "rb"))["project"]["dependencies"]; subprocess.check_call([sys.executable, "-m", "pip", "install", "--no-cache-dir", *deps])'
COPY orders ./orders
RUN pip install --no-cache-dir --no-deps .

FROM python:3.12-slim
ENV PATH="/opt/venv/bin:$PATH"
RUN useradd --create-home --uid 1000 app && install -d -o app -g app /data
COPY --from=build /opt/venv /opt/venv
WORKDIR /app
COPY alembic.ini ./
COPY orders/migrations ./orders/migrations
WORKDIR /data
ENV ORDERS_DATABASE_URL=sqlite:////data/orders.db
USER app
EXPOSE 8000
HEALTHCHECK --interval=5s --timeout=2s --start-period=5s --retries=8 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=1)"
CMD ["sh", "-ec", "cd /app && alembic upgrade head && exec uvicorn orders.main:app --host 0.0.0.0 --port 8000"]
