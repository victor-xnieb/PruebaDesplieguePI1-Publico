[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/Z0bGZ_L-)

# VictorTeam

Aplicacion Django para el Consultorio Juridico ICESI. El proyecto integra autenticacion por rol, menus principales para estudiante y profesor, registro de estudiantes con carga de PDF y un modulo academico para seguimiento de casos, historial y metricas.

## Como ejecutar el proyecto

### Opcion 1. Usar PostgreSQL local

1. Crea una base de datos PostgreSQL llamada `victorteam`.
2. Crea el archivo `django-VictorTeam/.env` con este contenido base:

```env
DB_ENGINE=postgresql
DB_NAME=victorteam
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
```

3. Ejecuta estos comandos desde la raiz del repositorio:

```powershell
cd .\django-VictorTeam\
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py bootstrap_demo
python manage.py runserver
```

### Opcion 2. Usar una base PostgreSQL remota

Si el equipo ya cuenta con una base compartida, puedes usar una conexion remota configurando `DATABASE_URL` en `django-VictorTeam/.env`:

```env
DATABASE_URL=postgresql://usuario:password@host:5432/base_de_datos?sslmode=require
```

Luego ejecuta:

```powershell
cd .\django-VictorTeam\
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py bootstrap_demo
python manage.py runserver
```

### Opcion 3. Respaldo local con SQLite

Si no tienes PostgreSQL instalado, el proyecto conserva un respaldo local con SQLite:

```powershell
cd .\django-VictorTeam\
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py bootstrap_demo
python manage.py runserver
```

Si la base local presenta errores despues de cambiar entre varias ramas:

```powershell
del .\db.sqlite3
python manage.py migrate
python manage.py bootstrap_demo
python manage.py runserver
```

### Datos demo y pruebas

- `python manage.py bootstrap_demo` crea los usuarios base del sistema.
- Al abrir la aplicacion, si la base esta vacia de casos academicos demo, el proyecto los carga automaticamente en las tablas reales.
- Si se desea refrescar manualmente esos datos, se puede ejecutar `python manage.py seed_academic_demo`.

Para correr las pruebas:

```powershell
cd .\django-VictorTeam\
.\.venv\Scripts\Activate.ps1
python manage.py test tasks
```

## Acceso rapido a la aplicacion

### Rutas principales

- Inicio de seleccion de rol: `http://127.0.0.1:8000/`
- Login por rol: `http://127.0.0.1:8000/login/`
- Menu del estudiante: `http://127.0.0.1:8000/dashboard/student/`
- Menu del profesor: `http://127.0.0.1:8000/dashboard/teacher/`
- Registro de estudiante: `http://127.0.0.1:8000/students/register/`
- Metricas academicas del estudiante: `http://127.0.0.1:8000/students/metrics/`
- Panel academico del profesor: `http://127.0.0.1:8000/professor/dashboard/`
- Detalle academico del caso: `http://127.0.0.1:8000/cases/CJ-2026-184/`
- Admin de Django: `http://127.0.0.1:8000/admin/`

### Credenciales demo

Usuarios creados por `python manage.py bootstrap_demo`:

- Estudiante: `estudiante_demo / Demo12345*`
- Profesor: `profesor_demo / Demo12345*`
- Administrador: `admin_demo / Demo12345*`

Usuarios creados automaticamente por la carga demo academica:

- Estudiante con metricas: `estudiante_demo / Demo12345*`
- Profesor academico 1: `profesor.demo / Demo12345*`
- Profesor academico 2: `profesora.demo / Demo12345*`

## Estado actual de la aplicacion

### 1. Control de acceso por rol

- Seleccion de perfil para estudiante, profesor o administrador.
- Inicio de sesion validando existencia del usuario, contrasena y coherencia con el rol seleccionado.
- Redireccion al menu principal correspondiente al perfil autenticado.

### 2. Menus principales

- Menu del estudiante con notificaciones y accesos a sus servicios.
- Menu del profesor con accesos al registro de estudiantes y al panel academico.
- Navegacion lateral mediante menu hamburguesa y atajos de regreso en vistas clave.

### 3. Registro de estudiantes

- Formulario con nombres, apellidos, correo, telefono, EPS y documento en PDF.
- Validacion real del archivo cargado.
- Almacenamiento del documento en `media/student_documents/`.
- Vista de confirmacion con el resumen del registro.

### 4. Panel academico del profesor

- Vista `Casos en seguimiento` con casos activos del profesor autenticado.
- Busqueda por estudiante, codigo o asunto.
- Filtros por estado y prioridad.
- Navegacion directa desde cada caso hacia el detalle academico.

### 5. Historial academico por caso

- Vista de detalle del caso juridico con estudiante, profesor, fecha limite y area juridica.
- Trazabilidad cronologica de eventos academicos.
- Creacion y edicion de eventos de seguimiento.
- Visualizacion y actualizacion de notas por categoria.

### 6. Metricas academicas del estudiante

- Vista propia del estudiante para consultar su rendimiento academico.
- Indicadores de casos asignados, casos cerrados, avance, tiempo promedio y rendimiento promedio.
- Filtros por rango de fechas y sala juridica.
- Restriccion de acceso para impedir consultas sobre metricas de otro estudiante.

### 7. Administracion y datos de apoyo

- Panel de administracion de Django para usuarios, estudiantes, roles, casos, historial y metricas.
- Carga automatica de datos demo para facilitar pruebas y demostraciones.
- Documentacion organizada por sprint dentro de la carpeta [`docs/`](./docs/).

## Base tecnica actual

- Framework principal: Django
- Base de datos recomendada: PostgreSQL
- Respaldo local opcional: SQLite
- Dependencia de PostgreSQL: `psycopg[binary]`
- Aplicacion principal: `tasks`

### Modelos principales

- `Student`
- `UserRole`
- `Case`
- `CaseHistoryEntry`
- `CaseMetricScore`

### Servicios principales

- `tasks/services/academic_history_service.py`
- `tasks/services/student_metrics_service.py`
- `tasks/services/teacher_dashboard_service.py`
- `tasks/services/demo_data_service.py`

## Estructura general del repositorio

- `django-VictorTeam/`: proyecto Django principal.
- `django-VictorTeam/tasks/`: app con vistas, modelos, servicios, templates y pruebas.
- `docs/`: documentacion organizada por sprint.

## Documentacion

Toda la documentacion del proyecto se centraliza en [`docs/`](./docs/).

- Indice general de entregables: [`docs/README.md`](./docs/README.md)
- Sprint 0: [artefactos](./docs/sprint_0/)
- Sprint 1: [artefactos](./docs/sprint_1/)
