"""Modelo mecánico con la conectividad y las fuerzas del material docente."""
import math
from malla_2d import crear_malla, fuerzas_superiores


def propiedades(mapdl, p, Ec):
    mapdl.et(1, p['tipo'])
    mapdl.keyopt(1, 1, p['keyopt_1'])
    mapdl.keyopt(1, 3, p['keyopt_3'])
    mapdl.r(1, p['b_mm'])
    for mat, E, nu in [(1, p['Em_MPa'], p['num']), (2, Ec, p['nuc'])]:
        mapdl.mp('EX', mat, E)
        mapdl.mp('PRXY', mat, nu)
    mapdl.type(1)
    mapdl.real(1)


def contorno_y_carga(mapdl, malla, q):
    mapdl.allsel('ALL')
    mapdl.d(malla.apoyo_a, 'UX', 0)
    mapdl.d(malla.apoyo_a, 'UY', 0)
    mapdl.d(malla.apoyo_b, 'UY', 0)
    with mapdl.non_interactive:
        for nodo, fy in fuerzas_superiores(malla, q):
            mapdl.f(int(nodo), 'FY', float(fy))


def extraer(mapdl, malla):
    out = {
        'u_c_mm': mapdl.get_value('NODE', malla.consulta_u, 'U', 'Y'),
        'RAy_N': mapdl.get_value('NODE', malla.apoyo_a, 'RF', 'FY'),
        'RBy_N': mapdl.get_value('NODE', malla.apoyo_b, 'RF', 'FY'),
    }
    for mat, nodo, campo in [(1, malla.consulta_m, 'sx_m_MPa'),
                             (2, malla.consulta_c, 'sx_c_MPa')]:
        mapdl.esel('S', 'MAT', '', mat)
        mapdl.nsle('S')
        out[campo] = mapdl.get_value('NODE', nodo, 'S', 'X', 'ESOL')
        mapdl.allsel('ALL')
    return out


def ejecutar_caso(mapdl,p,malla_data,q,Ec,log_path):
    mapdl.finish()
    mapdl.clear('NOSTART')
    mapdl.prep7()
    propiedades(mapdl,p,Ec)
    m=crear_malla(malla_data['nx'],malla_data['nym'],malla_data['nyc'],p['L_mm'],p['hm_mm'],p['hc_mm'])
    # Geometria suministrada: no modifica la definicion mecanica.
    with mapdl.non_interactive:
        for nid,x,y in m.nodos:mapdl.n(int(nid),float(x),float(y),0.)
        for eid,mat,n1,n2,n3,n4 in m.elementos:
            mapdl.mat(int(mat)); mapdl.e(int(n1),int(n2),int(n3),int(n4))
    nelem = int(mapdl.get_value('ELEM', 0, 'COUNT'))
    nnodos = int(mapdl.get_value('NODE', 0, 'COUNT'))
    if (nelem, nnodos) != (len(m.elementos), len(m.nodos)):
        raise ValueError('El tamaño del modelo MAPDL difiere de la malla solicitada')
    contorno_y_carga(mapdl,m,q)
    mapdl.allsel('ALL');mapdl.finish();mapdl.slashsolu()
    mapdl.antype('STATIC');mapdl.nlgeom('OFF');mapdl.outres('ALL','ALL')
    response=mapdl.solve()
    log_path.write_text(str(response),encoding='utf-8')
    mapdl.finish();mapdl.post1();mapdl.set('LAST');mapdl.rsys(0);mapdl.allsel('ALL')
    out=extraer(mapdl,m)
    for key in ['u_c_mm','RAy_N','RBy_N','sx_m_MPa','sx_c_MPa']:
        if key not in out or not math.isfinite(float(out[key])):
            raise ValueError('Salida ausente/no finita: '+key)
    mapdl.allsel('ALL');mapdl.finish()
    return dict(out,nelem=nelem, nnodos=nnodos)
