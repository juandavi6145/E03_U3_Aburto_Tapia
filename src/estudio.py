import argparse
import csv
import json
from time import perf_counter
from contextlib import ExitStack
import traceback
from datetime import datetime
from pathlib import Path
from sesion import sesion_mapdl
from modelo import ejecutar_caso
ROOT=Path(__file__).resolve().parents[1]
FIELDS=['caso','malla','nx','nym','nyc','q_N_mm','Ec_MPa','estado','error',
        'nelem','nnodos','u_c_mm','RAy_N','RBy_N','sx_m_MPa','sx_c_MPa','log','tiempo_s']

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--fase',choices=['convergencia','parametrico'],required=True)
    ap.add_argument('--malla',choices=['M1','M2','M3'])
    args=ap.parse_args()
    if args.fase=='parametrico' and args.malla is None:
        ap.error('Justifique primero la discretizacion y especifique --malla')
    p=json.loads((ROOT/'datos/modelo.json').read_text())
    meshes=[]
    for r in csv.DictReader((ROOT/'datos/mallas.csv').open()):
        meshes.append(dict(malla=r['malla'],**{k:int(r[k]) for k in ['nx','nym','nyc']}))
    if args.fase=='convergencia':jobs=[('CONV_'+m['malla'],m,p['q_N_mm'],p['Ec_MPa']) for m in meshes]
    else:
        m=next(m for m in meshes if m['malla']==args.malla)
        jobs=[(r['caso'],m,float(r['q_N_mm']),float(r['Ec_MPa'])) for r in csv.DictReader((ROOT/'datos/casos.csv').open())]
    out=ROOT/'salidas'/(args.fase+'_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    out.mkdir(parents=True,exist_ok=False)
    (out/'modelo.json').write_text(json.dumps(p,indent=2))
    failures=0
    with (out/'resultados.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader()
        with ExitStack() as stack:
            try:
                mapdl = stack.enter_context(sesion_mapdl(out/'mapdl'))
                inicio_error = None
            except Exception as exc:
                inicio_error = f'{type(exc).__name__}: {exc}'
                (out/'inicio.out').write_text(traceback.format_exc(), encoding='utf-8')
            for name, m, q, ec in jobs:
                logfile = out/(name+'.out')
                row = dict(caso=name, **m, q_N_mm=q, Ec_MPa=ec, estado='ok',
                           error='', log=logfile.name)
                if inicio_error:
                    row.update(estado='fallo', error=inicio_error, log='inicio.out')
                    failures += 1
                else:
                    inicio = perf_counter()
                    try:
                        row.update(ejecutar_caso(mapdl, p, m, q, ec, logfile))
                    except Exception as exc:
                        failures += 1
                        row.update(estado='fallo', error=f'{type(exc).__name__}: {exc}')
                        with logfile.open('a', encoding='utf-8') as registro:
                            registro.write(traceback.format_exc())
                    row['tiempo_s'] = perf_counter()-inicio
                w.writerow(row)
                f.flush()
    print('Registros:',out)
    if failures:
        raise SystemExit(f'{failures} casos sin solución válida. Revise sus registros.')
if __name__=='__main__':main()
