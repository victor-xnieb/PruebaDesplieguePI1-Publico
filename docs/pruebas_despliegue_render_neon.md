# Prueba inicial de despliegue en Render y Neon

## Objetivo

Realizar una prueba inicial de despliegue de la aplicacion Django de VictorTeam usando Render como servidor de aplicacion y Neon como base de datos PostgreSQL remota.

## Servicios elegidos

- Servidor de aplicacion: Render Web Service.
- Base de datos: Neon PostgreSQL.
- Rama usada para la prueba: `dev`.
- Directorio raiz configurado en Render: `django-VictorTeam`.

## Configuracion tecnica preparada

- Se agrego `gunicorn` como servidor WSGI para ejecutar Django en Render.
- Se agrego `whitenoise` para servir archivos estaticos generados por `collectstatic`.
- Se habilito configuracion por variables de entorno: `SECRET_KEY`, `DEBUG`, `DATABASE_URL`, `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS`.
- Se creo `build.sh` para instalar dependencias, recolectar archivos estaticos y aplicar migraciones.
- Se creo `render.yaml` como referencia reproducible para la configuracion del servicio.

## Comandos de Render

- Build Command: `bash build.sh`
- Start Command: `gunicorn victorTeam_app.wsgi:application`

## Variables de entorno esperadas

- `DEBUG=False`
- `SECRET_KEY`: valor generado por Render.
- `DATABASE_URL`: cadena de conexion de Neon con `sslmode=require`.
- `ALLOWED_HOSTS=.onrender.com,localhost,127.0.0.1`
- `CSRF_TRUSTED_ORIGINS=https://*.onrender.com`

## Evidencias sugeridas

- Captura del fork en GitHub mostrando la rama `dev`.
- Captura del servicio creado en Render mostrando repositorio, rama `dev`, Root Directory, Build Command y Start Command.
- Captura de las variables de entorno en Render ocultando credenciales sensibles.
- Captura de Neon mostrando el proyecto/base PostgreSQL activa.
- Captura del log de Render donde se vea instalacion de dependencias, `collectstatic`, `migrate` y arranque con `gunicorn`.
- Captura de la URL `.onrender.com`, aunque muestre error parcial si la prueba no queda completamente funcional.
- Si falla, captura del error de Render y explicacion breve del estado de la prueba.

## Resultado de la prueba

Pendiente por completar despues del intento en Render.

## Observaciones

Esta prueba no busca dejar un despliegue definitivo, sino validar que la aplicacion puede conectarse a un servidor de aplicacion externo y a una base de datos PostgreSQL remota. Cualquier error encontrado debe registrarse como hallazgo para el siguiente sprint.
