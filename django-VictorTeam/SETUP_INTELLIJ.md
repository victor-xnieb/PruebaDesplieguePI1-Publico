# Configuracion local en IntelliJ

## 1. Abrir el proyecto correcto

Abre esta carpeta como proyecto:

`C:\Users\keond\IdeaProjects\20261-g1-pi1-victorteam\django-VictorTeam`

## 2. Configurar el interprete de Python

1. Ve a `File > Project Structure > SDKs` o `Settings > Python Interpreter`.
2. Elige `Add Interpreter`.
3. Selecciona `Existing environment`.
4. Usa este ejecutable:

`C:\Users\keond\IdeaProjects\20261-g1-pi1-victorteam\django-VictorTeam\.venv\Scripts\python.exe`

## 3. Comandos base del proyecto

Desde la terminal ubicada en `django-VictorTeam`:

```powershell
.\.venv\Scripts\Activate.ps1
python manage.py runserver
```

Si vas a trabajar con PostgreSQL, define antes las variables de entorno:

```powershell
$env:DB_ENGINE="postgresql"
$env:DB_NAME="victorteam"
$env:DB_USER="postgres"
$env:DB_PASSWORD="postgres"
$env:DB_HOST="localhost"
$env:DB_PORT="5432"
```

Para revisar que todo este bien:

```powershell
python manage.py check
python manage.py test
```

## 4. Inicializar la base local

Si clonas el proyecto de cero y ya tienes PostgreSQL listo:

```powershell
python manage.py migrate
python manage.py bootstrap_demo
```

Si todavia no tienes PostgreSQL, puedes trabajar temporalmente sin las variables anteriores y el proyecto usara SQLite como respaldo local.

Eso crea usuarios de prueba y deja el admin listo. Los casos academicos demo se cargan automaticamente al primer uso de la aplicacion; si quieres refrescarlos manualmente tambien puedes ejecutar `python manage.py seed_academic_demo`.

## 5. Credenciales de desarrollo

- `estudiante_demo / Demo12345*`
- `profesor_demo / Demo12345*`
- `admin_demo / Demo12345*`
- `profesor.demo / Demo12345*`
- `profesora.demo / Demo12345*`

El usuario `admin_demo` tambien entra a `/admin/`.

## 6. Flujo rapido para trabajar

1. Activa `.venv`.
2. Corre `python manage.py runserver`.
3. Abre `http://127.0.0.1:8000/`.
4. Entra con uno de los usuarios demo segun el rol que quieras probar.

## 7. Si IntelliJ no detecta Django

Configura estas referencias manualmente:

- Archivo de configuracion: `victorTeam_app/settings.py`
- Script principal: `manage.py`
- Carpeta del proyecto Django: `django-VictorTeam`
