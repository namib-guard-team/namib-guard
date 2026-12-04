FROM node:22-bookworm-slim AS frontend
WORKDIR /build
COPY packages/litha-loader /packages/litha-loader
COPY frontend/package*.json ./
RUN npm ci --ignore-scripts
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /srv
COPY backend/requirements-ci.txt .
RUN python -m pip install --no-cache-dir --require-hashes --only-binary=:all: -r requirements-ci.txt
COPY backend/app ./app
COPY --from=frontend /build/dist ./site
RUN useradd --system --uid 10001 namib && mkdir /data && chown namib /data
USER namib
ENV NG_SITE_DIR=/srv/site NG_DATABASE_URL=sqlite:////data/namib.db
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
