# Web app image. Set CMD to your server (it must listen on 0.0.0.0:8000).
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim
WORKDIR /app
COPY pyproject.toml uv.lock README.md ./
COPY src ./src
RUN uv sync --locked --no-dev
USER nobody
CMD ["/app/.venv/bin/python", "-m", "app"]
# Streamlit: CMD ["/app/.venv/bin/streamlit", "run", "src/app/ui/streamlit_app.py", "--server.port=8000", "--server.address=0.0.0.0"]
