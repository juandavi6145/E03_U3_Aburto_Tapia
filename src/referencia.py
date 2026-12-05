"""Euler–Bernoulli para dos rectángulos solidarios. Unidades: N, mm, MPa."""
from math import isfinite


def seccion(p, Ec):
    """Centro elástico medido desde la fibra inferior y rigidez flexional."""
    b, hm, hc, Em = (p[k] for k in ('b_mm', 'hm_mm', 'hc_mm', 'Em_MPa'))
    if not all(isfinite(v) and v > 0 for v in (b, hm, hc, Em, Ec)):
        raise ValueError('Dimensiones y módulos deben ser positivos y finitos')
    capas = [(Em, hm, hm / 2), (Ec, hc, hm + hc / 2)]
    ybar = sum(E*b*h*y for E, h, y in capas) / sum(E*b*h for E, h, y in capas)
    D = sum(E*(b*h**3/12 + b*h*(y-ybar)**2) for E, h, y in capas)
    return {'ybar_mm': ybar, 'D_N_mm2': D}


def referencia(p, q, Ec):
    """q positivo hacia abajo; tracción y reacciones hacia arriba, positivas."""
    L = p['L_mm']
    if not isfinite(q) or q < 0 or not isfinite(L) or L <= 0:
        raise ValueError('Se requieren L positiva y q descendente finita')
    s = seccion(p, Ec)
    ybar, D = s['ybar_mm'], s['D_N_mm2']
    M = q*L**2/8
    ym = p['hm_mm']/2
    yc = p['hm_mm'] + p['hc_mm']/2
    return dict(s, momento_N_mm=M, flecha_mm=5*q*L**4/(384*D),
                RAy_N=q*L/2, RBy_N=q*L/2,
                sx_m_MPa=p['Em_MPa']*(ybar-ym)*M/D, sx_c_MPa=Ec*(ybar-yc)*M/D)
