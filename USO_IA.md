# Declaración de asistencia generativa

El registro inicial describe el avance anterior a ANSYS. El cierre con las corridas reales está al final.

**Herramienta y fecha.** ChatGPT Work (Codex), 5 de diciembre de 2026. El encargo fue desarrollar el producto grupal de una viga bicapa APDL/PyMAPDL desde el material docente. No se elaboraron respuestas individuales. Se conservó la plantilla de defensa original.

| Propósito | Material incorporado | Comprobación, incidencia y decisión |
|---|---|---|
| Formular el modelo y la solución de viga | Macro APDL, funciones mecánicas en Python y referencia Euler–Bernoulli | Contraste con el contrato docente y la documentación ANSYS de PLANE182 y *GET. Cuadratura independiente de la sección, equilibrio analítico y comprobación de carga nodal. Los ensayos de comandos son de software. Las cinco salidas de M1 coincidieron en las ejecuciones de APDL y PyMAPDL |
| Automatizar el estudio | Registro de fallos de arranque, cálculo de cambios, equivalencia, repetibilidad, decisión, tablas y gráficos | El esqueleto dejaba el CSV vacío al fallar el arranque. Se corrigió y se obtuvieron tres registros reales de fallo. Las pruebas adicionales ensayan la lectura de CSV, la exclusión de resultados fallidos y los gráficos en una carpeta temporal |
| Interpretar y comunicar | Borrador LaTeX, esquema, curva analítica, auditoría e instrucciones Windows | Revisión contra la rúbrica, lectura de las magnitudes y control del PDF. Se separó la predicción analítica del estado de cada simulación. El prefijo y la pauta se corrigieron según Moodle |
| Preparar la trazabilidad | README, bitácora, versiones y manifiesto | Las verificaciones ejecutadas por el asistente se identifican como tales. No se asignaron horas, revisiones o commits de trabajo intelectual a los integrantes |

## Ejecución y revisión del equipo

Juan Tapia Cerrudo ejecutó MAPDL 26.1 en Windows el 5 de diciembre de 2026 y aportó los registros del caso base, las tres mallas y los nueve casos de sensibilidad. ChatGPT ayudó a regenerar las tablas y figuras y a redactar el informe a partir de esos registros.

Jeffry Aburto Monja revisó las reacciones de apoyo. Ambos integrantes revisaron el trabajo en conjunto. Como consta en BITACORA.md, las reacciones de aproximadamente 20 kN por apoyo equilibran la carga total de 40 kN. El equipo eligió M1 porque frente a M3 la flecha cambia un 0,841 % y las tensiones longitudinales menos de un 0,14 %, dentro de los límites del estudio.
