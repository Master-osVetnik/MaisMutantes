#!/usr/bin/env python3
"""Uso: source ambiente.sh; $PY folhas_simples.py. Refaz só zumbi-simples-*, afogado-simples-* e zumbi-com-mumia."""
from comum import *
import zumbi_simples as Z, afogado_simples as W, deserto
assert os.path.basename(AQUI)=='v3-zumbi',AQUI
N=dict(zd='D, Espichado',ze='E, Peito Estufado',zf='F, Queixo Caído',ad='D, Cabeleira de Algas',ae='E, Nadadeiras',af='F, Inchado'); g=lambda m,y,E:foto(m,y,E,1700)
VA={'z':('parado','andando','ataque'),'a':('parado','nadando','ataque')}
M_={(q+v,p):pronto('zumbi_'+v if q=='z' else 'afogado_s'+v,getattr(dict(z=Z,a=W)[q],v)(p)) for q in 'za' for v in 'def' for p in VA[q]}
def comum_(q,y,E):
    t=desenho.m('zombie','zombie/zombie') if q=='z' else desenho.pc((0,0,0),(0,0,0),1,desenho.m('drowned','zombie/drowned'),desenho.m('drowned#outer','zombie/drowned_outer_layer'))
    i,_=desenho.foto(t,y,esc=E,L=1700,pitch=10); return i,(abs(i-FUNDO).max(-1)>1)
L_=lambda ims,ls:(ims,ls,int(max(np.ptp(np.where(k)[0]) for _,k in ims))+82)
for k in N: m=M_[k,'parado'][0]; a,b=medidas(m); print(k,conta(m),'peças',np.round((b-a)/16,1))
for q,n in(('z','zumbi'),('a','afogado')):
    ks=[q+v for v in 'def']; mov=VA[q][1]
    salva(f'{AQUI}/{n}-simples-3-versoes.png',[L_([comum_(q,y,7)]+[g(M_[k,'parado'],y,7) for k in ks],['comum']+[N[k]+l for k in ks]) for y,l in((0,''),(35,': 3/4'),(90,': lado'),(205,': costas'))])
    salva(f'{AQUI}/{n}-simples-poses.png',[L_([g(M_[k,p],y,6.5) for p,y in((mov,35),(mov,90),('ataque',35),('ataque',90))],[N[k]+': '+mov,mov+', lado','atacando','atacando, lado']) for k in ks])
mu=pronto('deserto_a',deserto.a())
def fila(q,y,mum): return [comum_(q,y,6)]+[g(M_[q+v,'parado'],y,6) for v in 'def']+([g(mu,y,6)] if mum else [])
z=fila('z',35,1); a=fila('a',35,0)
salva(AQUI+'/zumbi-com-mumia.png',[L_(z,['Zumbi comum']+[N['z'+v] for v in 'def']+['Múmia (escolhida)']),L_(a,['Afogado comum']+[N['a'+v] for v in 'def']),L_([preta(i) for i in z[:4]+a[1:]+z[4:]],['comum']+['Zumbi '+v for v in 'DEF']+['Afogado '+v for v in 'DEF']+['Múmia'])])
