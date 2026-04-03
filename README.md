[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/Z0bGZ_L-)

# VictorTeam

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
