# API para Cloud Run. La configuración llega por variables de entorno (ver config/settings.py).
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
# Los CSS del admin quedan dentro de la imagen y los sirve WhiteNoise.
RUN python manage.py collectstatic --noinput

# Con home: gunicorn guarda ahí el socket de su servidor de control.
RUN useradd --create-home app
USER app

# Cloud Run pone PORT (8080). Un proceso con hilos: la mayor parte del tiempo se espera a la base o a Pl@ntNet.
CMD exec gunicorn config.wsgi --bind ":${PORT:-8080}" --workers 1 --threads 8 --timeout 0
