[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/Z0bGZ_L-)

# VictorTeam

Aplicacion web desarrollada en Django para apoyar el trabajo del Consultorio Juridico ICESI. Actualmente permite autenticacion por roles, menus diferenciados para estudiante y profesor, registro de estudiantes, panel academico del profesor, seguimiento historico de casos y consulta de metricas academicas del estudiante.

## Como correr la aplicacion

Para una revision rapida, el proyecto puede ejecutarse con SQLite sin necesidad de configurar una base de datos externa. Desde la raiz del repositorio, ejecuta estos comandos en PowerShell:

```powershell
cd .\django-VictorTeam\
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py check
python manage.py test
python manage.py migrate
python manage.py bootstrap_demo
python manage.py runserver
```

- `python manage.py check` valida que la configuracion general de Django este correcta.
- `python manage.py test` ejecuta las pruebas automatizadas del proyecto.
- `python manage.py migrate` crea o actualiza las tablas de la base local.
- `python manage.py bootstrap_demo` crea los usuarios demo principales.
- `python manage.py runserver` levanta la aplicacion en `http://127.0.0.1:8000/`.

Si ya habias corrido el proyecto antes y quieres volver a probarlo desde una base local limpia, puedes borrar `db.sqlite3` y repetir la misma secuencia:

```powershell
cd .\django-VictorTeam\
del .\db.sqlite3
.\.venv\Scripts\Activate.ps1
python manage.py migrate
python manage.py bootstrap_demo
python manage.py runserver
```

El archivo `db.sqlite3` no se sube al repositorio, asi que cada persona puede regenerarlo localmente sin afectar al equipo.

## Acceso rapido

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

Usuarios creados por la carga demo academica:

- Estudiante con metricas: `estudiante_demo / Demo12345*`
- Profesor academico 1: `profesor.demo / Demo12345*`
- Profesor academico 2: `profesora.demo / Demo12345*`

## Como probar la aplicacion

Una vez levantes el servidor, abre `http://127.0.0.1:8000/`. La aplicacion carga automaticamente los casos y metricas demo en la primera navegacion si la base local esta vacia.

### Flujo sugerido para profesor con casos cargados

1. Entra a la pantalla inicial.
2. Selecciona el rol `Profesor`.
3. Inicia sesion con `profesor.demo / Demo12345*`.
4. Desde el menu del profesor, entra al panel academico en `http://127.0.0.1:8000/professor/dashboard/`.
5. Alli deberias ver varios casos cargados, incluyendo `CJ-2026-184` y `FAM-308`.
6. Abre `CJ-2026-184` para revisar el historial academico y las notas por categoria.

### Flujo sugerido para estudiante con metricas cargadas

1. Vuelve a la pantalla inicial.
2. Selecciona el rol `Estudiante`.
3. Inicia sesion con `estudiante_demo / Demo12345*`.
4. Entra a `http://127.0.0.1:8000/students/metrics/`.
5. Alli deberias ver cargadas las metricas academicas asociadas al caso `CJ-2026-184`.

### Flujo sugerido para revisar el admin

1. Selecciona el rol `Administrador`.
2. Inicia sesion con `admin_demo / Demo12345*`.
3. Entra a `http://127.0.0.1:8000/admin/`.
4. Desde alli puedes revisar usuarios, estudiantes, casos, historial y metricas.

## Base de datos

El proyecto esta preparado para trabajar principalmente con PostgreSQL y puede conectarse tanto a una base local como a una base remota compartida mediante `DATABASE_URL` o variables `DB_*`.

- PostgreSQL es la opcion recomendada para desarrollo y despliegue.
- SQLite queda como respaldo local para pruebas rapidas o cuando no se tenga PostgreSQL disponible.
- La aplicacion puede cargar automaticamente datos demo academicos si la base no los tiene aun.

Si el equipo esta usando una base remota compartida, la primera conexion puede tardar un poco mas de lo normal. Esto puede pasar porque la base necesita responder por red y, en servicios gratuitos o compartidos, a veces requiere unos segundos adicionales para activarse.

## Funcionalidades implementadas hasta el momento

### 1. Control de acceso por roles

- Seleccion de perfil para estudiante, profesor o administrador.
- Inicio de sesion con validacion de usuario, contrasena y rol.
- Redireccion automatica al menu correspondiente segun el perfil autenticado.

### 2. Menus principales

- Menu del estudiante con notificaciones y accesos a servicios.
- Menu del profesor con accesos a registro y panel academico.
- Navegacion lateral mediante menu hamburguesa.
- Atajos de regreso en pantallas clave para mejorar la usabilidad.

### 3. Registro de estudiantes

- Formulario con nombres, apellidos, correo, telefono, EPS y documento en PDF.
- Validacion del archivo cargado.
- Almacenamiento del documento en `media/student_documents/`.
- Vista de confirmacion con el resumen del estudiante registrado.

### 4. Panel academico del profesor

- Visualizacion de casos activos en seguimiento.
- Busqueda por estudiante, codigo o asunto.
- Filtros por estado y prioridad.
- Navegacion directa desde cada caso hacia su detalle academico.

### 5. Historial academico por caso

- Vista de detalle del caso con estudiante, profesor, area juridica y fecha limite.
- Trazabilidad cronologica de eventos academicos.
- Creacion y edicion de eventos de seguimiento.
- Visualizacion y actualizacion de notas por categoria.

### 6. Metricas academicas del estudiante

- Vista propia del estudiante para consultar sus metricas.
- Indicadores de casos asignados, cerrados, avance, tiempo promedio y rendimiento promedio.
- Filtros por fechas y sala juridica.
- Restriccion de acceso a metricas ajenas.

### 7. Administracion y datos demo

- Panel de administracion de Django para usuarios, estudiantes, roles, casos, historial y metricas.
- Carga de usuarios demo y datos academicos demo.
- Documentacion organizada por sprint en la carpeta [`docs/`](./docs/).

## Base tecnica actual

- Framework principal: Django
- Base de datos recomendada: PostgreSQL
- Respaldo local opcional: SQLite
- Driver PostgreSQL: `psycopg[binary]`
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

- Indice general: [`docs/README.md`](./docs/README.md)
- Sprint 0: [artefactos](./docs/sprint_0/)
- Sprint 1: [artefactos](./docs/sprint_1/)
