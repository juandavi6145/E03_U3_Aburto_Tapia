# Declaración de asistencia generativa

El registro inicial describe el avance anterior a ANSYS. El cierre con las corridas reales está al final.

**Herramienta y fecha.** ChatGPT Work (Codex), 5 de diciembre de 2026. El encargo fue desarrollar el producto grupal de una viga bicapa APDL/PyMAPDL desde el material docente. No se elaboraron respuestas individuales. Se conservó la plantilla de defensa original.

| Propósito | Material incorporado | Comprobación, incidencia y decisión |
|---|---|---|
| Formular el modelo y la solución de viga | Macro APDL, funciones mecánicas en Python y referencia Euler–Bernoulli | Contraste con el contrato docente y la documentación ANSYS de PLANE182 y *GET. Cuadratura independiente de la sección, equilibrio analítico y comprobación de carga nodal. Los ensayos de comandos son de software. Falta validación de ambos recorridos en MAPDL |
| Automatizar el estudio | Registro de fallos de arranque, cálculo de cambios, equivalencia, repetibilidad, decisión, tablas y gráficos | El esqueleto dejaba el CSV vacío al fallar el arranque. Se corrigió y se obtuvieron tres registros reales de fallo. Las pruebas adicionales ensayan la lectura de CSV, la exclusión de resultados fallidos y los gráficos en una carpeta temporal |
| Interpretar y comunicar | Borrador LaTeX, esquema, curva analítica, auditoría e instrucciones Windows | Revisión contra la rúbrica, lectura de las magnitudes y control del PDF. Se separó la predicción analítica del estado de cada simulación. El prefijo y la pauta se corrigieron según Moodle |
| Preparar la trazabilidad | README, bitácora, versiones y manifiesto | Las verificaciones ejecutadas por el asistente se identifican como tales. No se asignaron horas, revisiones o commits de trabajo intelectual a los integrantes |

**Decisión de uso.** El avance contiene código generado con asistencia y material docente identificado. La aceptación del código y la interpretación final por parte de ambos integrantes, la revisión cruzada y la ejecución con motor autorizado siguen abiertas.

## Cierre numérico del 5 de diciembre
El usuario ejecutó MAPDL 26.1 en Windows y aportó las corridas APDL, convergencia y barrido. ChatGPT regeneró las tablas y figuras y actualizó el informe. La revisión personal de ambos integrantes y el envío a Moodle requieren constancia del equipo.
