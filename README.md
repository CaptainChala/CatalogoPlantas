# Catálogo de plantas

Catálogo web para la tienda de plantas de mi mamá: ella sube plantas con fotos y los clientes consultan por WhatsApp.
La app móvil, desde donde se administra el catálogo, está en el repo `PlantasMobile` y usa esta misma API.

| Capa | Tecnología |
|---|---|
| Back | Django 5.2, Django REST Framework, Pillow, SQLite (PostgreSQL si existe `POSTGRES_DB`) |
| Front | React 19 + TypeScript, Vite, TanStack Query, Vitest |
| CI | GitHub Actions: tests back contra Postgres real, lint + tests + build front |

## Correr en local

```bash
# Back (terminal 1)
cd backend
python -m venv .venv && .venv\Scripts\activate   # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser                 # usuario administrador
python manage.py runserver                       # http://localhost:8000/admin

# Front (terminal 2)
cd frontend
npm install
cp .env.example .env                             # número de WhatsApp de la tienda
npm run dev                                      # http://localhost:5173
```

Tests: `python manage.py test` (back) · `npm test` (front).

## Estructura

```
backend/plants/
  models.py       Plant + PlantPhoto (1 planta → N fotos, ordenables)
  validators.py   límite de 5 MB y foto completa (no cortada)
  images.py       achica la foto, la endereza y le quita el GPS
  selectors.py    lecturas: las vistas no arman querysets
  serializers.py  forma del JSON
  views.py        solo HTTP: permisos + qué selector usar; login con token
  admin.py        panel de administración con vista previa de fotos
frontend/src/
  api/plants.ts   tipos + fábrica de queries (key y fetch juntos)
  lib/format.ts   precio CLP y link de WhatsApp (funciones puras, testeadas)
  components/     PlantCard
```

## Decisiones

- **Una responsabilidad por capa:** vista = HTTP, selector = consulta, serializer = formato, validator = regla de la foto. Cambiar el orden del catálogo toca un solo archivo.
- **Sin capas de más:** no hay repositorios ni interfaces sin un segundo uso; en Django serían sobre-ingeniería.
- **Sin N+1:** `prefetch_related("photos")` y un test que fija 3 queries sin importar cuántas plantas haya (`test_list_has_no_n_plus_one`).
- **Seguro por defecto:** el permiso global de DRF es `IsAdminUser`; el catálogo abre lectura explícitamente con `AllowAny`. El login acepta solo staff y 10 intentos por minuto.
- **Precio como entero:** CLP no tiene decimales; nunca `float` para plata.
- **Config por entorno:** `DJANGO_SECRET_KEY` es obligatoria fuera de debug; Postgres si existe `POSTGRES_DB`.
- **Reconocer plantas sin costo:** `/api/identify/` consulta [Pl@ntNet](https://my.plantnet.org) (gratis hasta 500 fotos al día) con `PLANTNET_API_KEY`. La key vive solo en el servidor, nunca en la app, y la foto sale sin EXIF.
- **Sin CORS en dev:** el proxy de Vite manda `/api` y `/media` al back.

## API

| Ruta | Quién | Qué |
|---|---|---|
| `GET /api/plants/?search=&page=` · `GET /api/plants/<id>/` | Todos | Catálogo |
| `POST /api/login/` | Staff | Entrega el token |
| `POST /api/plants/` · `PATCH`/`DELETE /api/plants/<id>/` | Staff | Administrar |
| `POST /api/photos/` (multipart `plant` + `image`) · `DELETE /api/photos/<id>/` | Staff | Fotos |
| `POST /api/identify/` (multipart `image`) | Staff | Sugiere el nombre de la planta de la foto |

## Producción

Corre en PythonAnywhere (plan gratis) con SQLite y las fotos en `backend/media/`. Ninguno de los dos está en git, así que un deploy no los toca.

- **Deploy:** en una consola de PythonAnywhere, `cd ~/CatalogoPlantas && git pull --ff-only origin main` y Reload en la pestaña Web. Si trae migraciones, primero un respaldo y después `workon plantas && cd backend && python manage.py migrate`.
- **Respaldo semanal:** `bash backend/scripts/respaldo.sh` guarda la base y las fotos en `~/respaldos/prod-AAAA-MM-DD.tar.gz` y deja los 4 más nuevos. Se corre a mano una vez por semana y antes de cada migración, porque el plan gratis no tiene tareas programadas.
- **Restaurar:** `cd ~/CatalogoPlantas/backend && tar xzf ~/respaldos/prod-AAAA-MM-DD.tar.gz` y Reload.
- **Plan gratis:** la app se apaga si no se extiende cada mes con "Run until 1 month from today" en la pestaña Web.

## Próximos pasos

- Filtros por nombre y disponibilidad, y categorías (interior, exterior, suculentas).
- Página de detalle con galería.
- Miniaturas para que la lista cargue más rápido en el celular.
- Dockerfile del back y deploy con Postgres y fotos en S3.
