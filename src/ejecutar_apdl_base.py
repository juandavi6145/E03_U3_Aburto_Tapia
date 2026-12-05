from pathlib import Path
from datetime import datetime
import shutil,json,math,traceback
from sesion import sesion_mapdl
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
    source=ROOT/'apdl/modelo_base.mac'
    if 'PENDIENTE' in source.read_text().upper():raise SystemExit('Complete el APDL base y retire PENDIENTE.')
    run=ROOT/'salidas'/('apdl_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    run.mkdir(parents=True)
    for path in (ROOT/'apdl').glob('*.mac'):shutil.copy2(path,run/path.name)
    try:
        with sesion_mapdl(run) as mapdl:
            response=mapdl.input(str(run/'modelo_base.mac'))
            (run/'ejecucion.out').write_text(str(response),encoding='utf-8')
            results={k:float(mapdl.parameters[k]) for k in ['UMID','RAY','RBY','SXM','SXC']}
        if not all(math.isfinite(v) for v in results.values()):
            raise ValueError('Salida APDL no finita')
    except Exception:
        with (run/'ejecucion.out').open('a',encoding='utf-8') as log:
            log.write(traceback.format_exc())
        raise
    (run/'resultados_apdl.json').write_text(json.dumps(results,indent=2))
    print(run)
