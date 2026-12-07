# Website and API in one container, for hosting. Needs the model in backend/ml/model_files.
FROM node:22-alpine AS web
WORKDIR /app
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ .
# An empty API address makes the website call the server it was loaded from.
RUN VITE_API_URL= npm run build

FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends libglib2.0-0 && rm -rf /var/lib/apt/lists/*
WORKDIR /srv
COPY backend/requirements.txt .
# TensorFlow and Keras are pinned to the versions the exported model was checked with.
RUN pip install --no-cache-dir -r requirements.txt tensorflow==2.22.0 keras==3.16.0
COPY backend/app ./app
COPY backend/ml ./ml
COPY --from=web /app/dist ./web
RUN useradd --create-home appuser && mkdir -p /srv/storage && chown appuser /srv/storage
USER appuser
ENV WEB_DIR=/srv/web STORAGE_DIR=/srv/storage
CMD ["sh", "-c", "exec uvicorn app.main:create_app --factory --host 0.0.0.0 --port ${PORT:-8000} --no-access-log"]
