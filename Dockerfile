FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PORT=8080 \
    HD_LLM_BACKEND=aistudio

WORKDIR /app

# Install Python deps first so we cache that layer.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy only what the runtime needs (.dockerignore strips the heavy stuff).
COPY src ./src
COPY api ./api
COPY data ./data
COPY scripts ./scripts
COPY media ./media
# Keep this list the same as the assets in scripts/prepare_vercel_static.py.
COPY *.html shared.css shared.js analytics.js research-workspace.css research-workspace.js \
     favicon.svg og-image.svg sitemap.xml robots.txt vercel.json ./

# Run as a user without root rights.
RUN useradd --system --no-create-home app
USER app

EXPOSE 8080

CMD ["python3", "scripts/cloud_run_server.py"]
