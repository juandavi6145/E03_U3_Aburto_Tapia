"""Genera las filas LaTeX y una recomendación reproducible a partir de la auditoría."""
import json
from pathlib import Path
from postproceso import ABS, LIMITES, diferencia


def cumple_malla(previa, fina):
    for k,lim in LIMITES.items():
        a,b=previa[k],fina[k]
        if k=='u_c_mm': a,b=abs(a),abs(b)
        unidad='mm' if k=='u_c_mm' else 'MPa'
        err,u=diferencia(a,b,unidad)
        if err>(lim if u=='%' else ABS[unidad]): return False
    return True


def decision(tabla,checks):
    if any(r['estado']!='ok' for r in tabla):
        return None,'Se requieren tres mallas resueltas.'
    for prueba in ('equilibrio_reacciones','resultante_nodal_entrada'):
        control=[r for r in checks if r['caso'].startswith('CONV_') and r['prueba']==prueba]
        if len(control)!=3 or any(r['cumple']!='sí' for r in control):
            return None,'Revise el equilibrio y la integración de las cargas.'
    eq=[r for r in checks if r['prueba'].startswith('equivalencia_')]
    if len(eq)!=5 or any(r['cumple']!='sí' for r in eq):
        return None,'Falta demostrar equivalencia entre las implementaciones M1.'
    m1,m2,m3=tabla
    if not cumple_malla(m2,m3):
        return None,'El refinamiento M2 a M3 excede al menos un límite. Diagnosticar antes del barrido.'
    if cumple_malla(m1,m2) and cumple_malla(m1,m3):
        return 'M1','M1 satisface las bandas frente a M2 y M3 con el menor número de elementos.'
    return 'M2','M2 satisface las bandas frente a M3 con un cuarto de sus elementos. M1 excede una banda.'


def numero(n):
    return f'{n:.5g}'.replace('.',',') if isinstance(n,(float,int)) else 's/d'


def resumen(root,tabla,checks):
    malla,motivo=decision(tabla,checks)
    (root/'salidas/decision_malla.json').write_text(json.dumps(dict(malla=malla,motivo=motivo),indent=2,ensure_ascii=False),encoding='utf-8')
    informe=root/'informe'
    informe.mkdir(exist_ok=True)
    filas=[]
    for r in tabla:
        datos=[r['malla'],str(r['nnodos_geometria']),str(r['nelem_geometria'])]+[
            numero(r[k]) for k in ('u_c_mm','RAy_N','RBy_N','sx_m_MPa','sx_c_MPa')]
        filas.append(' & '.join(datos)+r' \\')
    (informe/'tabla_mallas.tex').write_text(r'\def\filasMallas{%'+'\n'+'\n'.join(filas)+'%\n}\n',encoding='utf-8')
    texto=motivo if malla else 'La selección de malla queda abierta. '+motivo
    (informe/'decision.tex').write_text(texto+'\n',encoding='utf-8')
