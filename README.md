[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/Z0bGZ_L-)

# VictorTeam

Aplicacion Django para el Consultorio Juridico ICESI. Hasta el momento contiene el estado integrado del proyecto con control de acceso por rol, menus principales, registro de estudiante con carga de PDF y modulo academico del profesor.

## Ejecucion del codigo

### Opcion recomendada: PostgreSQL

1. Crea una base de datos PostgreSQL llamada `victorteam` desde pgAdmin o con `createdb victorteam`.
2. Copia `django-VictorTeam/.env.example` a `.env` o define las variables de entorno en tu terminal.
3. Ejecuta estos comandos desde la raiz del repositorio:

```powershell
$env:DB_ENGINE="postgresql"
$env:DB_NAME="victorteam"
$env:DB_USER="postgres"
$env:DB_PASSWORD="postgres"
$env:DB_HOST="localhost"
$env:DB_PORT="5432"

cd .\django-VictorTeam\
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py bootstrap_demo
python manage.py runserver
```

Al abrir la aplicacion, si la base no tiene casos academicos demo, el proyecto los carga automaticamente en las tablas reales (`Case`, `CaseHistoryEntry` y `CaseMetricScore`). `seed_academic_demo` sigue disponible por si quieren refrescar manualmente esos datos.

### Opcion local de respaldo: SQLite

Si aun no tienes PostgreSQL instalado, el proyecto mantiene un respaldo local con SQLite para no bloquear pruebas internas del equipo:

```powershell
cd .\django-VictorTeam\
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py bootstrap_demo
python manage.py runserver
```

Si vienes de cambiar entre muchas ramas y aparece un error con la base local SQLite, elimina la base y repite:

```powershell
del .\db.sqlite3
python manage.py migrate
python manage.py bootstrap_demo
python manage.py runserver
```

## Rutas principales

- Inicio de seleccion de rol: `http://127.0.0.1:8000/`
- Login por rol: `http://127.0.0.1:8000/login/`
- Menu del estudiante: `http://127.0.0.1:8000/dashboard/student/`
- Menu del profesor: `http://127.0.0.1:8000/dashboard/teacher/`
- Registro de estudiante: `http://127.0.0.1:8000/students/register/`
- Metricas academicas del estudiante: `http://127.0.0.1:8000/students/metrics/`
- Panel academico del profesor: `http://127.0.0.1:8000/professor/dashboard/`
- Detalle academico del caso: `http://127.0.0.1:8000/cases/CJ-2026-184/`
- Admin de Django: `http://127.0.0.1:8000/admin/`

## Credenciales demo

Usuarios creados por `python manage.py bootstrap_demo`:

- Estudiante: `estudiante_demo / Demo12345*`
- Profesor: `profesor_demo / Demo12345*`
- Administrador: `admin_demo / Demo12345*`

Usuarios creados automaticamente al abrir la aplicacion o por `python manage.py seed_academic_demo`:

- Estudiante con metricas: `estudiante_demo / Demo12345*`
- Profesor academico 1: `profesor.demo / Demo12345*`
- Profesor academico 2: `profesora.demo / Demo12345*`

## Funcionalidades implementadas

### 1. Control de acceso por rol

- Seleccion de perfil: estudiante, profesor o administrador.
- Login validando existencia del usuario, contrasena y coherencia con el rol seleccionado.
- Redireccion al menu principal correspondiente al rol.

### 2. Menus principales

- Menu del estudiante con notificaciones y servicios.
- Menu del profesor con notificaciones y accesos a registro y panel academico.
- Navegacion lateral mediante menu hamburguesa.

### 3. Registro de estudiante

- Formulario con campos:
  - nombres
  - apellidos
  - correo electronico
  - numero de telefono
  - documento en PDF
  - EPS
- Validacion real del archivo PDF.
- Guardado del documento en `media/student_documents/`.
- Pantalla de confirmacion con resumen del estudiante registrado.
- Navegacion desde el registro al menu principal y al panel academico del profesor.

### 4. Historial academico por caso

- Vista de detalle academico del caso juridico.
- Visualizacion de codigo, asunto, estudiante, profesor, fecha limite y area juridica.
- Trazabilidad con eventos cronologicos.
- Creacion y edicion de eventos.
- Visualizacion y actualizacion de notas por categoria.
- Cambio automatico de color segun el valor de la nota.

### 5. Panel academico del profesor

- Vista `Casos en seguimiento`.
- Casos activos del profesor autenticado.
- Busqueda por estudiante, codigo o asunto.
- Filtros por estado y prioridad.
- Navegacion directa desde cada tarjeta al detalle academico del caso.
- Menu hamburguesa con acceso al menu principal, panel academico y registro de estudiante.

### 6. Metricas academicas del estudiante

- Vista propia del estudiante para consultar sus metricas.
- Tarjetas con cantidad de casos asignados, casos cerrados, avance, tiempo promedio de atencion y rendimiento promedio.
- Filtros por rango de fechas y sala juridica.
- Restriccion de acceso para impedir que un estudiante consulte metricas de otro.

## Base tecnica actual

- Framework: Django
- Base de datos recomendada para desarrollo y despliegue: PostgreSQL
- Respaldo local opcional: SQLite (`django-VictorTeam/db.sqlite3`)
- App principal: `tasks`
- Modelos principales:
  - `Student`
  - `UserRole`
  - `Case`
  - `CaseHistoryEntry`
  - `CaseMetricScore`
- Servicios:
  - `tasks/services/academic_history_service.py`
  - `tasks/services/student_metrics_service.py`
  - `tasks/services/teacher_dashboard_service.py`

## Pruebas

Para ejecutar las pruebas:

```powershell
cd .\django-VictorTeam\
.\.venv\Scripts\Activate.ps1
python manage.py test tasks
```

## Documentacion

La documentacion del proyecto fue centralizada en [`docs/`](./docs/) para facilitar la navegacion en GitHub. Los artefactos estan organizados por sprint y por tipo de entregable.

- Indice general: [`docs/README.md`](./docs/README.md)

## Sprint 0

- Informe del sprint 0: [carpeta](./docs/sprint_0/informe/) | [PDF](./docs/sprint_0/informe/plantilla_informe_sprint_0_grupo_3.pdf)
- Modelo de datos: [carpeta](./docs/sprint_0/modelo_de_datos/) | [modelo entidad relacion](./docs/sprint_0/modelo_de_datos/modelo_entidad_relacion.pdf) | [modelo relacional](./docs/sprint_0/modelo_de_datos/modelo_relacional.pdf)
- Diagrama de clases: [carpeta](./docs/sprint_0/diagrama_de_clases/) | [Diagrama buro final.pdf](./docs/sprint_0/diagrama_de_clases/Diagrama%20buro%20final.pdf) | [Buro Final.vpp](./docs/sprint_0/diagrama_de_clases/Buro%20Final.vpp)
- Diagramas de secuencia: [carpeta](./docs/sprint_0/diagramas_de_secuencia/) | [HU 1](./docs/sprint_0/diagramas_de_secuencia/hu_1_registro_de_estudiante_con_carga_academica.pdf) | [HU 2](./docs/sprint_0/diagramas_de_secuencia/hu_2_actualizacion_de_carga_academica_del_estudiante.pdf) | [HU 5](./docs/sprint_0/diagramas_de_secuencia/hu_5_consulta_de_metricas_academicas_del_estudiante.pdf) | [HU 7](./docs/sprint_0/diagramas_de_secuencia/hu_7_emision_de_alertas_academicas_por_plazos.pdf)
- Plan de pruebas: [carpeta](./docs/sprint_0/plan_de_pruebas/) | [PDF](./docs/sprint_0/plan_de_pruebas/plan_de_pruebas_victor_team.pdf)
- Seguimiento de dailys: [carpeta](./docs/sprint_0/seguimiento_dailys/) | [PDF](./docs/sprint_0/seguimiento_dailys/formato_de_seguimiento_dailys_grupo_3.pdf)
- Aprendizaje autonomo: [carpeta](./docs/sprint_0/aprendizaje_autonomo/)
- Anexos: [carpeta](./docs/sprint_0/anexos/) | [Sprint0.zip](./docs/sprint_0/anexos/Sprint0.zip)
