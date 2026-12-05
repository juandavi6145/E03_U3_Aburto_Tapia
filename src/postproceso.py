"""Audita una corrida por fase; los resultados fallidos nunca entran al cálculo."""
import argparse
import csv
import json
import math
from pathlib import Path
from estudio import FIELDS, ROOT
from malla_2d import crear_malla, fuerzas_superiores
from referencia import referencia

VARIABLES = {'u_c_mm': ('UMID','mm'), 'RAy_N': ('RAY','N'), 'RBy_N': ('RBY','N'),
             'sx_m_MPa': ('SXM','MPa'), 'sx_c_MPa': ('SXC','MPa')}
ABS = {'mm':1e-8, 'N':1e-4, 'MPa':1e-8}
LIMITES = {'u_c_mm':2., 'sx_m_MPa':5., 'sx_c_MPa':5.}
VER = 'caso prueba valor referencia tolerancia unidad cumple observacion'.split()


def leer(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def guardar(path, campos, filas):
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)


def diferencia(valor, ref, unidad):
    """Umbral absoluto para denominadores próximos a cero."""
    delta = abs(valor-ref)
    if abs(ref) <= ABS[unidad]:
        return delta, unidad
    return 100*delta/abs(ref), '%'


def cargar(folder, plan, mallas):
    if folder is None:
        return {}
    rows = leer(folder/'resultados.csv')
    if {r['caso'] for r in rows} != set(plan) or len(rows) != len(plan):
        raise ValueError(f'{folder}: casos duplicados, faltantes o inesperados')
    salida = {}
    for r in rows:
        nombre = r['caso']
        if not set(FIELDS[:-1]) <= r.keys():
            raise ValueError('Columnas incompletas')
        m = mallas[r['malla']]
        if any(int(r[k]) != int(m[k]) for k in ('nx','nym','nyc')):
            raise ValueError('Divisiones inconsistentes: '+nombre)
        q, ec = plan[nombre]
        if (float(r['q_N_mm']), float(r['Ec_MPa'])) != (q,ec):
            raise ValueError('Entradas distintas del plan: '+nombre)
        if nombre.startswith('CONV_') and nombre != 'CONV_'+r['malla']:
            raise ValueError('Malla de convergencia inconsistente')
        if not r['log'] or not (folder/r['log']).is_file():
            raise ValueError('Registro ausente: '+nombre)
        if r['estado'] == 'ok':
            for k in VARIABLES:
                r[k] = float(r[k])
                if not math.isfinite(r[k]): raise ValueError('Salida no finita: '+nombre)
            nx, ny = int(m['nx']), int(m['nym'])+int(m['nyc'])
            if (int(r['nelem']),int(r['nnodos'])) != (nx*ny,(nx+1)*(ny+1)):
                raise ValueError('Conteos MAPDL inconsistentes: '+nombre)
        elif r['estado'] != 'fallo' or not r['error'] or any(r[k] for k in VARIABLES):
            raise ValueError('Estado o salidas inconsistentes: '+nombre)
        salida[nombre] = r
    if not next(iter(plan)).startswith('CONV_') and len({r['malla'] for r in rows}) != 1:
        raise ValueError('El barrido debe usar una sola malla')
    return salida


def ultima(out, fase):
    carpetas = sorted(p for p in out.glob(fase+'_*') if p.is_dir())
    return carpetas[-1] if carpetas else None


def analizar(root, conv_dir, par_dir, apdl_dir):
    out = root/'salidas'
    out.mkdir(exist_ok=True)
    p = json.loads((root/'datos/modelo.json').read_text())
    mallas = {m['malla']:m for m in leer(root/'datos/mallas.csv')}
    plan = {r['caso']:(float(r['q_N_mm']),float(r['Ec_MPa'])) for r in leer(root/'datos/casos.csv')}
    base = p['q_N_mm'], p['Ec_MPa']
    convplan = {'CONV_'+k:base for k in mallas}
    for folder in (conv_dir, par_dir):
        if folder and json.loads((folder/'modelo.json').read_text()) != p:
            raise ValueError('El modelo registrado difiere de datos/modelo.json')
    conv = cargar(conv_dir, convplan, mallas)
    par = cargar(par_dir, plan, mallas)
    apdl = {}
    if apdl_dir and (apdl_dir/'resultados_apdl.json').is_file():
        apdl = json.loads((apdl_dir/'resultados_apdl.json').read_text())
        if not all(math.isfinite(apdl[k]) for k,_ in VARIABLES.values()):
            raise ValueError('Registro APDL no finito')
    checks, comp, equivalencia, tabla, barrido = [], [], [], [], []
    def check(caso, prueba, valor='', ref='', tol='', unidad='', cumple='sin evidencia', nota=''):
        checks.append(dict(zip(VER,(caso,prueba,valor,ref,tol,unidad,cumple,nota))))
    def evaluar(caso, prueba, valor, ref, tolerancia, unidad):
        err, u = diferencia(valor,ref,unidad)
        tol = tolerancia if u=='%' else ABS[unidad]
        bien = err <= tol
        check(caso,prueba,err,0,tol,u,'sí' if bien else 'no','Error absoluto' if u!='%' else 'Diferencia relativa')
        return bien
    analitica = []
    for caso,(q,ec) in plan.items():
        analitica.append(dict(caso=caso,q_N_mm=q,Ec_MPa=ec,**referencia(p,q,ec)))
    guardar(out/'referencia_analitica.csv',analitica[0].keys(),analitica)
    for name,m in mallas.items():
        mesh = crear_malla(*(int(m[k]) for k in ('nx','nym','nyc')),p['L_mm'],p['hm_mm'],p['hc_mm'])
        resultante = math.fsum(v for _,v in fuerzas_superiores(mesh,base[0]))
        ref = -base[0]*p['L_mm']
        check('CONV_'+name,'resultante_nodal_entrada',resultante,ref,ABS['N'],'N',
              'sí' if abs(resultante-ref)<=ABS['N'] else 'no','Fuerzas integradas en Python')
        row = conv.get('CONV_'+name,{})
        tabla.append(dict(m, nelem_geometria=len(mesh.elementos),nnodos_geometria=len(mesh.nodos),
                          estado=row.get('estado','sin ejecutar'), **{k:row.get(k,'') for k in [*VARIABLES,'tiempo_s']}))
    for caso,(q,ec) in {**convplan,**plan}.items():
        r = {**conv,**par}.get(caso,{})
        valida = r.get('estado')=='ok'
        if caso in plan:
            data = dict.fromkeys(FIELDS,'')
            data.update(caso=caso,q_N_mm=q,Ec_MPa=ec,estado='sin ejecutar')
            data.update(r)
            if r:
                data['log'] = (par_dir.relative_to(out)/r['log']).as_posix() if par_dir.is_relative_to(out) else str(par_dir/r['log'])
            barrido.append(data)
        if not valida:
            check(caso,'equilibrio_reacciones',tol=0.1,unidad='%',nota=r.get('error','Sin ejecución'))
            continue
        evaluar(caso,'equilibrio_reacciones',r['RAy_N']+r['RBy_N'],q*p['L_mm'],0.1,'N')
        a = referencia(p,q,ec)
        for k,(_,u) in VARIABLES.items():
            ref = -a['flecha_mm'] if k=='u_c_mm' else a[k]
            delta,du = diferencia(r[k],ref,u)
            comp.append(dict(caso=caso,variable=k,unidad=u,MAPDL=r[k],Euler_Bernoulli=ref,
                             diferencia_absoluta=abs(r[k]-ref),discrepancia=delta,unidad_discrepancia=du))
            check(caso,'contraste_EB_'+k,r[k],ref,'',u,'informativo','Referencia analítica independiente')
    for i in range(1,len(tabla)):
        fina, previa = tabla[i],tabla[i-1]
        for k,(_,u) in VARIABLES.items():
            crit = LIMITES.get(k) if fina['malla']=='M3' else None
            name = previa['malla']+'-'+fina['malla']
            if fina['estado']==previa['estado']=='ok':
                v,ref = previa[k],fina[k]
                if k=='u_c_mm': v,ref=abs(v),abs(ref)
                cambio,du = diferencia(v,ref,u)
                fina['cambio_'+k] = cambio
                fina['unidad_cambio_'+k] = du
                if crit: evaluar(name,'convergencia_'+k,v,ref,crit,u)
            elif crit:
                check(name,'convergencia_'+k,tol=crit,unidad='%',nota='Sin pareja válida')
    r = conv.get('CONV_M1',{})
    for k,(key,u) in VARIABLES.items():
        row = dict(variable=k,unidad=u,APDL=apdl.get(key,''),PyMAPDL=r.get(k,''),
                   dif_abs='',dif_rel_pct='',tolerancia=0.0001,unidad_tol='%',cumple='sin evidencia')
        if apdl and r.get('estado')=='ok':
            ref = apdl[key]
            err,du = diferencia(r[k],ref,u)
            bien = evaluar('M1','equivalencia_'+k,r[k],ref,0.0001,u)
            row.update(dif_abs=abs(r[k]-ref),dif_rel_pct=err if du=='%' else '',
                       tolerancia=0.0001 if du=='%' else ABS[u],unidad_tol=du,cumple='sí' if bien else 'no')
        else: check('M1','equivalencia_'+k,tol=0.0001,unidad='%',nota='Falta al menos una ejecución M1')
        equivalencia.append(row)
    # Comparar cada carga extrema con la carga central del mismo módulo.
    for caso,(q,ec) in plan.items():
        if q==base[0]: continue
        medio = next(c for c,x in plan.items() if x==(base[0],ec))
        a,b = par.get(caso,{}),par.get(medio,{})
        for k,(_,u) in VARIABLES.items():
            if a.get('estado')==b.get('estado')=='ok':
                evaluar(caso,'linealidad_'+k,a[k],b[k]*q/base[0],0.0001,u)
            else: check(caso,'linealidad_'+k,tol=0.0001,unidad='%',nota='Sin pareja válida a Ec fijo')
    # P22 repite las entradas de la malla elegida en una sesión independiente.
    rep = par.get('P22',{})
    original = conv.get('CONV_'+rep.get('malla',''),{})
    for k,(_,u) in VARIABLES.items():
        if rep.get('estado')==original.get('estado')=='ok':
            evaluar('P22','repetibilidad_'+k,rep[k],original[k],0.0001,u)
        else: check('P22','repetibilidad_'+k,tol=0.0001,unidad='%',nota='Falta repetición válida')
    guardar(out/'verificacion.csv',VER,checks)
    campos = list(tabla[0])+[s+k for k in VARIABLES for s in ('cambio_','unidad_cambio_')]
    guardar(out/'convergencia.csv',campos,tabla)
    guardar(out/'equivalencia.csv',equivalencia[0].keys(),equivalencia)
    guardar(out/'comparacion_analitica.csv','caso variable unidad MAPDL Euler_Bernoulli diferencia_absoluta discrepancia unidad_discrepancia'.split(),comp)
    guardar(out/'sensibilidad.csv',FIELDS,barrido)
    fuentes = {k:(v.name if v else None) for k,v in [('apdl',apdl_dir),('convergencia',conv_dir),('parametrico',par_dir)]}
    (out/'procedencia.json').write_text(json.dumps(fuentes,indent=2))
    from resumen import resumen
    resumen(root,tabla,checks)
    from figuras import generar
    generar(root,p,tabla,barrido,analitica)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for fase in ('convergencia','parametrico','apdl'):
        parser.add_argument('--'+fase,type=Path,help='Directorio de esta ejecución (por defecto, la más reciente)')
    args=parser.parse_args()
    analizar(ROOT,*(getattr(args,k) or ultima(ROOT/'salidas',k) for k in ('convergencia','parametrico','apdl')))
    print('Tablas en salidas/ y figuras disponibles en informe/figures/.')
