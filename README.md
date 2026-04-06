[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/Z0bGZ_L-)

# VictorTeam

## Ejecucion del codigo

Ejecuta los siguientes comandos en este orden desde la raiz del repositorio:

```powershell
cd .\django-VictorTeam\
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_academic_demo
python manage.py runserver
```

Luego abre estas rutas en el navegador:

- Detalle academico del caso: `http://127.0.0.1:8000/cases/CJ-2026-184/`
- Admin de Django: `http://127.0.0.1:8000/admin/`

Credenciales demo para entrar por el admin y luego abrir la vista del caso:

- Usuario: `profesor.demo`
- Contrasena: `Demo12345*`

## Funcionalidad implementada en esta rama

Esta rama contiene la funcionalidad de mantenimiento del historial academico del estudiante por caso. El foco no es un historial global del estudiante, sino el seguimiento academico de cada caso juridico que el profesor supervisa.

### Que se puede hacer

- Abrir el detalle academico de un caso juridico.
- Ver la informacion general del caso: codigo, asunto, estudiante, profesor, fecha limite y area juridica.
- Consultar la trazabilidad del caso en orden cronologico.
- Agregar nuevos eventos de seguimiento.
- Editar eventos existentes de la trazabilidad.
- Visualizar las notas academicas asociadas por categoria.
- Modificar las notas con actualizacion automatica.
- Ver cambios visuales por color segun el rango de la nota.
- Cargar datos demo con `python manage.py seed_academic_demo`.

### Alcance tecnico actual

- La ruta principal del detalle academico es `cases/<case_code>/`.
- La funcionalidad se apoya en los modelos `Case`, `CaseHistoryEntry` y `CaseMetricScore`.
- La logica de lectura del detalle esta separada en un servicio.
- La vista maneja tanto trazabilidad como actualizacion de metricas.
- Se incluyo un seed demo para dejar casos, estudiantes, profesores y notas listos para pruebas manuales.

### Mejoras futuras sugeridas

- Agregar soporte para documentos asociados al caso.
- Incorporar comentarios o retroalimentacion con autores diferenciados.
- Registrar historial de cambios de las notas academicas.
- Agregar validaciones visuales y mensajes de confirmacion mas detallados.
- Mejorar la experiencia de edicion de eventos con formularios mas guiados.
- Integrar autenticacion propia del sistema y no depender del acceso por admin para pruebas.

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


## Ejecución del código

Para poder correr el codigo toca hacer lo siguiente 

1. En la terminal de visual studio code, toca colocar : cd .\django-VictorTeam\ , esto es para que posteriomente se haga ./venv/Scripts/activate , ya que debido al .gitignore se elimina cada vez que se sube el repositorio

2. Para correr el codigo toca usar python manage.py runserver , esto se hace una vez que el ./venv/ esta activo, para las pruebas es exactamente lo mismo pero con test en vez de runserver es decir que quedaria de esta forma python manage.py test

3. El nombre del admin es Adminstrador y la contraseña VictorTeam, esto es para ver la base de datos en este caso para ver la cantidad de estudiante registrados en la aplicación
