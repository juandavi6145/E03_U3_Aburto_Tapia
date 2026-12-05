# Evaluación 3 · Viga bicapa madera–hormigón

**Avance del producto grupal, 5 de diciembre de 2026.** Jeffry Aburto Monja y Juan Tapia Cerrudo. Universidad de Santiago de Chile, Ingeniería Civil en Obras Civiles. Herramientas Computacionales para Ingeniería II, profesor Carlos Felipe Guzmán. Repositorio público autorizado por el usuario.

La referencia Euler–Bernoulli y las tres mallas se evaluaron en Python. El motor MAPDL no se localizó al intentar la instalación, el caso APDL y la convergencia. El paquete PyMAPDL está instalado. La licencia solo se puede comprobar al iniciar el motor. Hay tres filas de convergencia con fallo de arranque y nueve casos planificados sin ejecutar. Véanse **AUDITORIA.md**, **BITACORA.md**, **USO_IA.md** y **salidas/entorno/**. La plantilla de defensa se conserva en su estado original.

## Organización

- **datos/** contiene el modelo base, tres mallas y nueve casos del docente, en N, mm y MPa. **CONSIGNA.html** y **CONTRATO_RESULTADOS.md** documentan el problema y las salidas.
- **apdl/** implementa el caso M1 por comandos. **src/modelo.py** implementa las tres etapas mecánicas mediante métodos PyMAPDL. La geometría y distribución de carga de **src/malla_2d.py** y **apdl/malla_base.mac** proceden del profesor. El lanzador local parte de **src/sesion.py**.
- **src/referencia.py** calcula la teoría de viga sin usar resultados MEF. **src/estudio.py** escribe una fila por caso, conserva el error de inicio o de solución y mide el tiempo de los casos que arrancan.
- **src/postproceso.py**, **src/resumen.py** y **src/figuras.py** regeneran tablas, decisión, filas LaTeX y figuras. **informe/** contiene la plantilla docente adaptada, el PDF y su bibliografía. El identificador institucional se obtuvo del encabezado de la rúbrica oficial. Se preservó el fondo blanco de la plantilla de artículo.

## Ejecutar en Windows desde VS Code

Extraer el proyecto en una carpeta local. Abrir la carpeta que contiene este README en VS Code. Usar la terminal de PowerShell. En el laboratorio puede seleccionarse directamente el intérprete autorizado, sustituyendo el valor de `$py`. Para crear un entorno propio con Python 3.12:

```powershell
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -m pytest -q
& $py src/verificar_instalacion.py
```

El último comando debe abrir una sesión local de ANSYS y cerrarla. Si el ejecutable instalado no se detecta, este bloque permite localizarlo en las dos rutas habituales y seleccionar la instalación autorizada. Para otra ubicación, introduzca su ruta completa.

```powershell
Get-ChildItem "C:\Program Files\ANSYS Inc","C:\Program Files\ANSYS Inc\ANSYS Student" -Recurse -Filter "ANSYS*.exe" -ErrorAction SilentlyContinue |
  Where-Object { $_.Name -match '^ANSYS\d+\.exe$' } | Select-Object -ExpandProperty FullName -Unique
$env:MAPDL_EXECUTABLE = Read-Host "Ruta completa del ejecutable MAPDL autorizado"
Test-Path -LiteralPath $env:MAPDL_EXECUTABLE
& $py src/verificar_instalacion.py
```

Con sesión operativa, revisar y ejecutar en este orden:

```powershell
& $py src/ejecutar_apdl_base.py
& $py src/estudio.py --fase convergencia
& $py src/postproceso.py
Get-Content salidas/equivalencia.csv
Get-Content salidas/convergencia.csv
Get-Content salidas/decision_malla.json
```

El macro escribe `salidas/apdl_FECHA/resultados_apdl.json` con UMID, RAY, RBY, SXM y SXC si la solución termina correctamente. En convergencia o barrido, el CSV de cada corrida y sus logs se ubican dentro de una carpeta fechada. En estas carpetas, el campo log es relativo al CSV. El reloj incluye montaje, solución y extracción. El archivo de versiones de una sesión abierta identifica el motor real.

**Decisión de malla.** Revisar equilibrio, equivalencia M1 y cambios de UY y las dos SX. Si M2→M3 incumple un límite, diagnosticar el contorno, los materiales, las selecciones y las singularidades de los apoyos antes del barrido. Si lo cumple, la regla propone M1 únicamente cuando también supera los contrastes M1→M2 y M1→M3 dentro de las bandas. En otro caso propone M2. La regla privilegia la malla verificada de menor número de elementos y conserva los tiempos para la discusión. Si se opta por M3 por una razón técnica, documentarla junto con el costo. La recomendación nula impide atribuir una malla al avance. Una vez revisada la decisión:

```powershell
$malla = (Get-Content salidas/decision_malla.json -Raw | ConvertFrom-Json).malla
if (-not $malla) { throw "Falta evidencia numérica para elegir la discretización" }
& $py src/estudio.py --fase parametrico --malla $malla
& $py src/postproceso.py
& $py -m pytest -q
& $py -m pip freeze | Set-Content -Encoding ascii requirements-lock.txt
& $py verificar_entrega.py .
```

El lock incluido es la captura real de este entorno Linux. En Windows se instalan las dependencias de requirements.txt y se registra el entorno que realmente resolvió los casos. En un entorno que ya dispone del motor pueden usarse los mismos comandos con `python` en vez de `& $py`. Para un servidor remoto del laboratorio use el procedimiento autorizado por el docente.

## Interpretar las salidas

El postproceso toma la última carpeta de cada fase, incluso si falló. No retrocede silenciosamente a una solución anterior. Para fijar la procedencia se pueden dar rutas con `--convergencia`, `--parametrico` y `--apdl` al mismo comando; use las carpetas hermanas de la corrida evaluada en salidas/. **procedencia.json** conserva los nombres elegidos. Un nuevo estudio debe procesar corridas del mismo modelo y barrido. La comprobación de entradas rechaza un identificador duplicado, divisiones inconsistentes, registros ausentes o salidas no finitas.

| Archivo en salidas/ | Uso |
|---|---|
| verificacion.csv | Contrato de ocho columnas. valor es el error para las pruebas porcentuales y la fuerza aplicada para la resultante. «Sin evidencia» indica que no se pudo evaluar |
| convergencia.csv | Conteos geométricos independientes, divisiones, respuestas del motor, tiempos y cambios respecto de la malla anterior |
| equivalencia.csv | APDL y PyMAPDL en M1, diferencia absoluta y relativa, tolerancia y resultado por variable |
| comparacion_analitica.csv | Contraste firmado con Euler–Bernoulli por caso válido. El UY de referencia es negativo. CSV solo con encabezado si no hay simulaciones |
| referencia_analitica.csv | Nueve predicciones de viga, incluyendo rigidez, centroide elástico y magnitud positiva de flecha |
| sensibilidad.csv | Nueve identificadores originales, estado, parámetros, discretización y salidas. Los valores del motor quedan vacíos cuando no hubo solución |
| decision_malla.json | Malla recomendada y fundamento o razón del bloqueo |

**Criterios.** Equilibrio ≤0,1 %. Cambio M2→M3 de la magnitud de UY ≤2 % y de cada SX ≤5 %. El denominador es la solución fina para los cambios, APDL para la equivalencia y Euler–Bernoulli para el contraste analítico. Las diferencias respecto de la viga son informativas. Para equivalencia de interfaces, repetibilidad de P22 y escalamiento con q, el avance propone 0,0001 %: se comparan soluciones del mismo operador lineal. Cuando la magnitud de referencia no supera 10⁻⁸ mm, 10⁻⁴ N o 10⁻⁸ MPa según la unidad, se utiliza esa tolerancia absoluta. Estos criterios requieren inspección de discrepancias y no establecen seguridad estructural.

**Reinicio.** Cada caso ejecuta FINISH y CLEAR,NOSTART antes de crear nodos y cargar. Si dos casos P22 y CONV tienen las mismas entradas en la malla elegida, sus cinco salidas se comparan en sesiones distintas. Se contrasta además cada nivel extremo de q contra el nivel central a igual Ec. Se comprueba la interfaz mediante índices comunes, las cotas de consulta y el área firmada de los elementos.

## Recompilar el informe y congelar la entrega

El postproceso escribe el esquema, la curva analítica, las filas de la tabla y el texto de decisión. Con tres mallas válidas genera `convergencia_MAPDL.pdf`, y con nueve casos válidos genera `sensibilidad_MAPDL.pdf`. Ambas figuras se incorporan condicionalmente a main.tex. **Después de ejecutar ANSYS, actualizar en main.tex el rótulo de avance, la tabla de estado, las comparaciones y la interpretación con los CSV reales**. Revisar visualmente todas las páginas y mantener el máximo de tres.

```powershell
Push-Location informe
pdflatex -halt-on-error main.tex
bibtex main
pdflatex -halt-on-error main.tex
pdflatex -halt-on-error main.tex
Copy-Item main.pdf E03_U3_Aburto_Tapia.pdf -Force
Pop-Location
```

También se puede compilar desde informe/ con `tectonic main.tex` (LaTeX con BibTeX integrado), como en esta edición. Overleaf admite la compilación normal del mismo main.tex. En la entrega se conserva únicamente la copia nombrada del PDF. El directorio defensa/ permanece como material individual sin resolver.

Trabajar en un clon del repositorio público del equipo para la versión definitiva. Actualizar BITACORA.md y USO_IA.md con la revisión real. Tras excluir archivos temporales y binarios del solver, congelar primero código, resultados e informe. Registrar ese hash en un segundo commit de manifiesto. Estos comandos presuponen que ya se revisaron los archivos seleccionados y el estado de los resultados:

```powershell
git status --short
git add .
git diff --cached --stat
git commit -m "Congelar resultados MAPDL e informe revisado"
$evaluado = (git rev-parse HEAD).Trim()
$env:E03_COMMIT = $evaluado
& $py -c "import json,os,pathlib; p=pathlib.Path('entrega.json'); d=json.loads(p.read_text(encoding='utf-8')); d.update(commit=os.environ['E03_COMMIT'],estado='producto_revisado_sin_constancia_de_envio'); p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+chr(10),encoding='utf-8')"
git add entrega.json
git commit -m "Registrar la revisión congelada en el manifiesto"
git push origin main
git ls-remote origin refs/heads/main
git archive --format=zip --prefix=E03_U3_Aburto_Tapia/ -o ../E03_U3_Aburto_Tapia.zip HEAD
Copy-Item informe/E03_U3_Aburto_Tapia.pdf ../E03_U3_Aburto_Tapia.pdf -Force
& $py verificar_entrega.py ../E03_U3_Aburto_Tapia.zip
```

Extraer el ZIP en una carpeta distinta, comparar el PDF interior y exterior y repetir las pruebas. En Moodle corresponden solo el PDF y el ZIP. Registrar el horario del envío efectivo. El verificador del profesor comprueba estructura y URL/hash, no resuelve el modelo ni otorga puntaje.
