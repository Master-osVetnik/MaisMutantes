#!/usr/bin/env python3
"""Uso: source ambiente.sh; $PY folhas_derretendo.py. Refaz só zumbi-derretendo-*.png."""
from comum import *
import zumbi_derretendo as Z, zumbi_nojento as NJ, deserto, afogado_inchado as AI
assert os.path.basename(AQUI)=='v3-zumbi',AQUI
N=dict(g='G (anterior)',j='J, Pingando',k='K, Meio Derretido',l='L, Desabando'); F=lambda m,y,E:foto(m,y,E,1700)
M_={(v,p):Z.pronto2('derretendo_'+v,getattr(Z,v)(p)) for v in 'jkl' for p in('parado','andando','ataque')}; M_['g','parado']=pronto('nojento_g',NJ.g())
def comum_(y,E): i,_=desenho.foto(desenho.m('zombie','zombie/zombie'),y,esc=E,L=1700,pitch=10); return i,(abs(i-FUNDO).max(-1)>1)
L_=lambda ims,ls:(ims,ls,int(max(np.ptp(np.where(k)[0]) for _,k in ims))+82)
for v in 'jkl':
    for p in('parado','andando','ataque'): m=M_[v,p][0]; a,b=medidas(m); print(v,p,conta(m),'peças',np.round((b-a)/16,1),'mais baixo',round(b[1],1))
salva(AQUI+'/zumbi-derretendo-3-versoes.png',[L_([comum_(y,7)]+[F(M_[v,'parado'],y,7) for v in 'gjkl'],['comum']+[N[v]+t for v in 'gjkl']) for y,t in((0,''),(35,': 3/4'),(90,': lado'),(205,': costas'))])
salva(AQUI+'/zumbi-derretendo-poses.png',[L_([F(M_[v,p],y,6.5) for p,y in(('andando',35),('andando',90),('ataque',35),('ataque',90))],[N[v]+': andando','andando, lado','atacando','atacando, lado']) for v in 'jkl'])
mu=pronto('deserto_a',deserto.a()); x=[comum_(35,6)]+[F(M_[v,'parado'],35,6) for v in 'jkl']+[F(mu,35,6),F(AI.BASE,35,6)]; n=['comum']+[N[v] for v in 'jkl']+['Múmia','Afogado Inchado']
salva(AQUI+'/zumbi-derretendo-juntos.png',[L_(x,n),L_([preta(q) for q in x],n)])
