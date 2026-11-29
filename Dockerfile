FROM python:3.12-slim
WORKDIR /app
COPY requirements-django.txt .
RUN pip install --no-cache-dir -r requirements-django.txt && useradd --create-home pulse
COPY --chown=pulse:pulse . .
USER pulse
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
