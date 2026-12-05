"""Pruebas independientes de MAPDL. Las filas de ensayo viven solo en tmp_path."""
import csv
import json
from contextlib import nullcontext
from pathlib import Path
import shutil
import sys
from unittest.mock import MagicMock, call

import numpy as np
import pytest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from referencia import referencia, seccion
from malla_2d import crear_malla, fuerzas_superiores
from modelo import propiedades, contorno_y_carga, extraer
from postproceso import ABS, FIELDS, VER, VARIABLES, analizar, cargar, diferencia, guardar, leer

P=json.loads((ROOT/'datos/modelo.json').read_text())


@pytest.mark.parametrize('ec',[24000,30000,36000])
def test_seccion_por_integracion(ec):
    # Cuadratura de Gauss en cada intervalo, independiente de ejes paralelos.
    t,w=np.polynomial.legendre.leggauss(3)
    y=np.r_[150*(1+t),300+50*(1+t)]
    dEA=np.r_[10000*200*150*w,ec*200*50*w]
    s=seccion(P,ec)
    assert sum(y*dEA)/sum(dEA)==pytest.approx(s['ybar_mm'])
    assert sum(dEA*(y-s['ybar_mm'])**2)==pytest.approx(s['D_N_mm2'])


def test_caso_base_y_unidades():
    a=referencia(P,8,30000)
    assert a==pytest.approx(dict(ybar_mm=250,D_N_mm2=17e12,momento_N_mm=25e6,
                                flecha_mm=3125/816,RAy_N=20000,RBy_N=20000,
                                sx_m_MPa=25/17,sx_c_MPa=-75/17))


@pytest.mark.parametrize('ec',[24000,30000,36000])
def test_linealidad_analitica(ec):
    a,b=referencia(P,6.4,ec),referencia(P,9.6,ec)
    for k in ['flecha_mm','momento_N_mm','RAy_N','RBy_N','sx_m_MPa','sx_c_MPa']:
        assert b[k]==pytest.approx(1.5*a[k])
    assert b['RAy_N']+b['RBy_N']==9.6*5000


@pytest.mark.parametrize('ec',[float('nan'),0,-1])
def test_modulo_invalido(ec):
    with pytest.raises(ValueError): referencia(P,8,ec)


@pytest.mark.parametrize('nx,nym,nyc',[(40,6,2),(80,12,4),(160,24,8)])
def test_contorno_y_carga(nx,nym,nyc):
    m=crear_malla(nx,nym,nyc)
    api=MagicMock()
    api.non_interactive=nullcontext()
    contorno_y_carga(api,m,8)
    assert api.d.call_args_list==[call(m.apoyo_a,'UX',0),call(m.apoyo_a,'UY',0),call(m.apoyo_b,'UY',0)]
    assert api.f.call_args_list==[call(int(i),'FY',float(f)) for i,f in fuerzas_superiores(m,8)]
    assert sum(c.args[2] for c in api.f.call_args_list)==-40000
    assert np.array_equal(m.nodos[[m.apoyo_a-1,m.apoyo_b-1,m.consulta_u-1],1:],
                          [[0,0],[5000,0],[2500,0]])


def test_orden_selecciones():
    m=crear_malla(40,6,2)
    api=MagicMock()
    propiedades(api,P,36000)
    assert api.keyopt.call_args_list==[call(1,1,2),call(1,3,3)]
    api.mp.assert_any_call('EX',2,36000)
    api.r.assert_called_once_with(1,200)
    api.reset_mock()
    extraer(api,m)
    assert api.method_calls[-8:]==[
        call.esel('S','MAT','',1),call.nsle('S'),call.get_value('NODE',m.consulta_m,'S','X','ESOL'),call.allsel('ALL'),
        call.esel('S','MAT','',2),call.nsle('S'),call.get_value('NODE',m.consulta_c,'S','X','ESOL'),call.allsel('ALL')]


def test_denominador_y_referencia_casi_nula():
    assert diferencia(98.,100.,'mm')==(2.,'%')
    assert diferencia(1e-9,0.,'mm')==(1e-9,'mm')


def prueba_fin_a_fin(tmp_path, fallo=False):
    # Series artificiales para probar el lector y las fórmulas, no el solver.
    shutil.copytree(ROOT/'datos',tmp_path/'datos')
    out=tmp_path/'salidas'
    carpetas=[out/f for f in ('conv','par','apdl')]
    for folder in carpetas: folder.mkdir(parents=True)
    mallas=leer(tmp_path/'datos/mallas.csv')
    casos=leer(tmp_path/'datos/casos.csv')
    for j,folder in enumerate(carpetas[:2]):
        shutil.copyfile(tmp_path/'datos/modelo.json',folder/'modelo.json')
        (folder/'test.out').write_text('Fixture artificial de pruebas')
        jobs=[(dict(caso='CONV_'+m['malla'],q_N_mm=8,Ec_MPa=30000),m) for m in mallas] if j==0 else [(c,mallas[1]) for c in casos]
        filas=[]
        for c,m in jobs:
            nx,ny=int(m['nx']),int(m['nym'])+int(m['nyc'])
            q=float(c['q_N_mm'])
            fila=dict(m,**c,estado='ok',log='test.out',error='',nelem=nx*ny,nnodos=(nx+1)*(ny+1),
                      tiempo_s=1,u_c_mm=-q,RAy_N=q*2500,RBy_N=q*2500,sx_m_MPa=q,sx_c_MPa=-q)
            if fallo and c['caso']=='CONV_M2':
                fila.update(dict.fromkeys(VARIABLES,''),estado='fallo',error='fallo de ensayo')
            filas.append(fila)
        guardar(folder/'resultados.csv',FIELDS,filas)
    (carpetas[2]/'resultados_apdl.json').write_text(json.dumps(dict(UMID=-8,RAY=20000,RBY=20000,SXM=8,SXC=-8)))
    analizar(tmp_path,*carpetas)
    return out


@pytest.mark.parametrize('fallo',[True,False])
def test_postproceso_con_y_sin_fallo(tmp_path,fallo):
    out=prueba_fin_a_fin(tmp_path,fallo)
    ver=leer(out/'verificacion.csv')
    assert list(ver[0])==VER
    assert len(leer(out/'sensibilidad.csv'))==9
    assert len(leer(out/'equivalencia.csv'))==5
    assert all(r['cumple']=='sí' for r in leer(out/'equivalencia.csv'))
    assert len(leer(out/'comparacion_analitica.csv'))==(55 if fallo else 60)
    con=[r for r in ver if r['prueba'].startswith('convergencia_')]
    assert len(con)==3
    assert {r['cumple'] for r in con}==({'sin evidencia'} if fallo else {'sí'})
    assert (tmp_path/'informe/figures/convergencia_MAPDL.pdf').exists()!=fallo
    assert (tmp_path/'informe/figures/sensibilidad_MAPDL.pdf').exists()
    assert all(r['cumple']=='sí' for r in ver if r['prueba'].startswith('linealidad_'))


def test_csv_rechaza_duplicados(tmp_path):
    guardar(tmp_path/'resultados.csv',['caso'],[{'caso':'P11'}]*2)
    with pytest.raises(ValueError,match='duplicados'):
        cargar(tmp_path,{'P11':(6.4,24000)},{})


def test_decision_condicionada_y_umbral_inclusivo():
    from resumen import decision
    a=[dict(estado='ok',u_c_mm=u,sx_m_MPa=1,sx_c_MPa=-2) for u in (-1.02,-1,-1)]
    checks=[dict(caso='CONV_'+str(i),prueba=p,cumple='sí')
            for i in range(3) for p in ('equilibrio_reacciones','resultante_nodal_entrada')]
    checks += [dict(caso='M1',prueba='equivalencia_'+k,cumple='sí') for k in VARIABLES]
    a[0]['u_c_mm']=-1.01
    assert decision(a,checks)[0]=='M1'
    a[0]['u_c_mm']=-1.03
    assert decision(a,checks)[0]=='M2'
    a[1]['u_c_mm']=-1.05
    assert decision(a,checks)[0] is None
    assert diferencia(98,100,'mm')==(2,'%')
