FROM python:3.14-slim
WORKDIR /usr/local/app
ENV CHROMA_HOST=host.docker.internal
ENV CHROMA_PORT=8000
# Install the application dependencies
COPY pyproject.toml uv.lock ./
RUN pip install --no-cache-dir uv
# Installiert nur die echten Laufzeit-Abhängigkeiten.

RUN uv sync --locked --no-dev --no-install-project --no-cache

COPY src ./src

# Installiert danach nur dein eigenes Projekt.
RUN uv sync --locked --no-dev --no-cache

# Copy in the source code
EXPOSE 8005

# Setup an app user so the container doesn't run as the root user
CMD ["uv","run","chroma_http_mcp" ]