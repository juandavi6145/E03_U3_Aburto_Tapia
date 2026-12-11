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

## Contribuciones y revisión conjunta

Juan Tapia Cerrudo ejecutó MAPDL 26.1 en Windows el 5 de diciembre y aportó los registros del caso base APDL, las tres mallas y los nueve casos de sensibilidad. ChatGPT asistió en el postproceso y la redacción. Jeffry Aburto Monja revisó las reacciones de apoyo. Juan confirmó que ambos revisaron el trabajo en conjunto.

### Conclusión del equipo

En el caso base, la carga uniforme de 8 N/mm sobre 5000 mm equivale a 40 kN hacia abajo. Cada apoyo entrega aproximadamente 20 kN hacia arriba, como se espera por simetría. La suma de las reacciones satisface el equilibrio vertical y el desequilibrio relativo queda por debajo del límite de 0,1 %.

Elegimos M1 para los nueve casos de sensibilidad. Al compararla con M3, tomando M3 como referencia, la flecha central cambia un 0,841 % y cada tensión longitudinal cambia menos de un 0,14 %. Estas diferencias quedan dentro de los criterios del estudio y M1 requiere 320 elementos frente a los 5120 de M3. Así podemos estudiar los cambios de carga y rigidez con una discretización común y un menor costo de cálculo.

Evidencia: salidas/convergencia.csv, salidas/verificacion.csv y salidas/decision_malla.json.
