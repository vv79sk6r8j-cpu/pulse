FROM node:22-slim AS frontend
WORKDIR /app
COPY . .
RUN npm install && npx vite build --config vite.django.config.ts && npm run build:math
FROM python:3.12-slim
WORKDIR /app
COPY requirements-django.txt .
RUN pip install --no-cache-dir -r requirements-django.txt && useradd --create-home pulse
COPY --chown=pulse:pulse . .
COPY --from=frontend --chown=pulse:pulse /app/frontend_build /app/frontend_build
USER pulse
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
