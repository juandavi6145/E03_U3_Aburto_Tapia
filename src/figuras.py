"""Figuras vectoriales. Los paneles de MAPDL requieren las series completas."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
import numpy as np

COLORES = ['#89511e','#00766d','#364774']
TRAZOS = ['o-','s--','^-.']


def guardar(fig,path):
    fig.savefig(path,bbox_inches='tight',pad_inches=.07,
                metadata={'CreationDate':None,'ModDate':None})
    plt.close(fig)


def esquema(carpeta,p):
    fig,ax=plt.subplots(figsize=(6.7,1.48))
    L,hm,hc=(p[k] for k in ('L_mm','hm_mm','hc_mm'))
    h=hm+hc
    for y,alto,color in [(0,hm,'#e9cea7'),(hm,hc,'#bed3d2')]:
        ax.add_patch(Rectangle((0,y),L,alto,fc=color,ec='#27454a',lw=.8))
    ax.text(.5*L,hm/2,'Madera  ·  300 mm',ha='center',va='center')
    ax.text(.5*L,hm+hc/2,'Hormigón  ·  100 mm',ha='center',va='center',fontsize=8)
    for x in np.linspace(0,L,17):
        ax.annotate('',xy=(x,h+3),xytext=(x,h+105),arrowprops=dict(arrowstyle='-|>',lw=.8,color='#00766d'))
    ax.plot([0,L],[h+105]*2,color='#00766d',lw=.8)
    ax.text(.5*L,h+127,'Carga uniforme q = 8 N/mm',ha='center',color='#00675e')
    for x in (0,L):
        ax.add_patch(Polygon([(x,0),(x-90,-70),(x+90,-70)],fc='white',ec='#27454a'))
    ax.plot([-110,110],[-78,-78],color='#27454a',lw=1.2)
    ax.plot([L-52,L+52],[-90,-90],'o',mfc='white',mec='#27454a',ms=3)
    ax.text(0,-130,'A · articulación',ha='left',va='top')
    ax.text(L,-130,'B · rodillo',ha='right',va='top')
    ax.text(L/2,-130,'Luz 5000 mm   |   Ancho común 200 mm',ha='center',va='top')
    ax.set(xlim=(-160,L+160),ylim=(-260,h+235))
    ax.axis('off')
    guardar(fig,carpeta/'esquema.pdf')


def sensibilidad(carpeta,filas,k,nombre):
    fig,ax=plt.subplots(figsize=(5.7,2.08),layout='constrained')
    ecs=sorted({float(r['Ec_MPa']) for r in filas})
    for ec,estilo,color in zip(ecs,TRAZOS,COLORES):
        serie=sorted((r for r in filas if float(r['Ec_MPa'])==ec),key=lambda r:float(r['q_N_mm']))
        ax.plot([float(r['q_N_mm']) for r in serie],[abs(float(r[k])) for r in serie],estilo,
                color=color,label=f'{ec/1000:g} GPa',markersize=4)
    ax.set(xlabel='Carga distribuida q [N/mm]',ylabel='Flecha central [mm]',
           xticks=sorted({float(r['q_N_mm']) for r in filas}))
    ax.legend(title='Hormigón',loc='upper left',ncol=3,fontsize=8)
    ax.grid(axis='y',alpha=.2)
    guardar(fig,carpeta/nombre)


def generar(root,p,convergencia,barrido,analitica):
    carpeta=root/'informe/figures'
    carpeta.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False})
    esquema(carpeta,p)
    sensibilidad(carpeta,analitica,'flecha_mm','sensibilidad_EB.pdf')
    if all(r['estado']=='ok' for r in convergencia):
        fig,axes=plt.subplots(1,3,figsize=(6.45,1.95),layout='constrained')
        for ax,k,ylabel in zip(axes,['u_c_mm','sx_m_MPa','sx_c_MPa'],['UY [mm]','SX madera [MPa]','SX hormigón [MPa]']):
            ax.plot([r['malla'] for r in convergencia],[r[k] for r in convergencia],'o-',color=COLORES[1])
            ax.set(xlabel='Malla',ylabel=ylabel)
            ax.ticklabel_format(axis='y',style='plain',useOffset=False)
            ax.grid(axis='y',alpha=.2)
        guardar(fig,carpeta/'convergencia_MAPDL.pdf')
    else:
        (carpeta/'convergencia_MAPDL.pdf').unlink(missing_ok=True)
    if all(r['estado']=='ok' for r in barrido):
        sensibilidad(carpeta,barrido,'u_c_mm','sensibilidad_MAPDL.pdf')
    else:
        (carpeta/'sensibilidad_MAPDL.pdf').unlink(missing_ok=True)
