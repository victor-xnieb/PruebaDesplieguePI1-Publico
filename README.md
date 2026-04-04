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

- Panel del profesor: `http://127.0.0.1:8000/professor/dashboard/`
- Detalle del caso: `http://127.0.0.1:8000/cases/CJ-2026-184/`
- Admin de Django: `http://127.0.0.1:8000/admin/`

Credenciales demo para entrar por el admin y luego abrir el panel:

- Usuario: `profesor.demo`
- Contrasena: `Demo12345*`

## Funcionalidad implementada en esta rama

Esta rama contiene la funcionalidad del panel academico del profesor, construida sobre la base del historial academico del caso. El objetivo es que el profesor pueda consultar rapidamente los casos activos bajo su seguimiento y navegar al detalle academico de cada uno.

### Que se puede hacer

- Visualizar el panel `Casos en seguimiento`.
- Ver solo los casos activos asignados al profesor autenticado.
- Buscar casos por nombre del estudiante, codigo del caso o asunto.
- Filtrar por estado del caso.
- Filtrar por prioridad del caso.
- Ver en cada tarjeta el codigo, area juridica, asunto, nombre del estudiante, prioridad, estado y fecha limite.
- Abrir el detalle del caso y entrar al historial academico ya implementado en HU_9.
- Cargar datos demo con `python manage.py seed_academic_demo`.

### Alcance tecnico actual

- La ruta principal del panel es `professor/dashboard/`.
- El panel usa una vista protegida por autenticacion.
- La logica de consulta y filtrado se encuentra separada en un servicio.
- La vista se apoya en los modelos `Case`, `Student`, `CaseHistoryEntry` y `CaseMetricScore`.
- Esta rama tambien incluye la base visual y funcional del detalle academico del caso para permitir la navegacion entre ambas pantallas.

### Mejoras futuras sugeridas

- Agregar filtros por fecha limite.
- Permitir ordenar por prioridad, fecha o estado.
- Incorporar paginacion cuando existan muchos casos.
- Agregar indicadores resumen en la parte superior del panel.
- Incorporar autenticacion propia del sistema, sin depender del acceso por admin para pruebas.
- Mejorar la experiencia visual de filtros activos y estados vacios.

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
