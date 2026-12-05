# Bitácora del producto grupal

El registro inicial describe el avance anterior a ANSYS. El cierre con las corridas reales está al final.

**Equipo** · Jeffry Aburto Monja y Juan Tapia Cerrudo. Los registros siguientes describen la asistencia realizada en ChatGPT Work el 5 de diciembre de 2026, hora de Santiago. La cuenta de GitHub identifica la publicación. El historial por sí solo no demuestra participación individual.

| Decisión o incidencia | Cambio efectuado en el avance | Evidencia reproducible |
|---|---|---|
| Usar el marco vigente de Moodle | Prefijo E03 para PDF y ZIP, H03 en el manifiesto y plazo 11 de diciembre a las 12:00. Usar la rúbrica oficial de 36 puntos | Capturas y rúbrica entregadas por el usuario. Diferencias detalladas en AUDITORIA.md |
| Mantener la idealización docente | Completar formulación, apoyos, carga y extracción en ambas interfaces con las mallas originales | apdl/modelo_base.mac, src/modelo.py y pruebas de contorno y selección |
| Verificar la sección independientemente | Contrastar el cálculo por ejes paralelos mediante cuadratura en cada capa | tests/test_producto.py y salidas/referencia_analitica.csv |
| Resolver un defecto del lanzador original | Un error al abrir la sesión ocurría antes del bucle de casos. Ahora queda una fila por caso con el error de arranque y su registro | salidas/convergencia_*/resultados.csv e inicio.out |
| No asignar malla sin resultados | Se excluyeron casos fallidos de curvas y decisiones. Se registraron los nueve casos previstos como sin ejecutar | salidas/verificacion.csv, sensibilidad.csv y decision_malla.json |
| Validar el flujo autónomo de Python | Probar cálculos, selección de material, tres apoyos escalares, CSV, fallos y regeneración de figuras con entradas artificiales en una carpeta temporal | salidas/entorno/pytest.txt. Estas pruebas no invocan ANSYS |
| Publicar el avance | El usuario pidió visibilidad pública. La revisión publicada del producto se identifica en el manifiesto posterior a su congelación | entrega.json y dos commits sucesivos de contenido y manifiesto |

## Distribución propuesta y revisión humana

Jeffry puede revisar la sección compuesta, el macro APDL, los apoyos, las fuerzas y las reacciones. Juan puede revisar la construcción PyMAPDL, la automatización, la convergencia y el postproceso. Cada integrante debe revisar la otra implementación. Ambos deberán contrastar evidencia, decidir la malla, cerrar el informe y validar el paquete.

La sesión no acredita contribuciones técnicas individuales ni revisión cruzada de los estudiantes. Al completarlas, añadir fecha, autor, archivo o decisión, prueba y hash real. Conservar por separado la revisión del avance y la revisión definitiva que se envíe a Moodle.

## Cierre numérico del 5 de diciembre
El usuario ejecutó MAPDL 26.1 en Windows y aportó las corridas APDL, convergencia y barrido. ChatGPT regeneró las tablas y figuras y actualizó el informe. La revisión personal de ambos integrantes y el envío a Moodle requieren constancia del equipo.
