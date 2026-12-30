#!/usr/bin/env python3
"""Uso: source ambiente.sh; $PY folhas_nojento.py. Refaz só zumbi-nojento-*.png."""
from comum import *
import zumbi_nojento as Z, deserto, afogado_inchado as AI
assert os.path.basename(AQUI)=='v3-zumbi',AQUI
N=dict(g='G, Derretendo',h='H, Desmontando',i='I, Bolhas'); F=lambda m,y,E:foto(m,y,E,1700)
M_={(v,p):pronto('nojento_'+v,getattr(Z,v)(p)) for v in 'ghi' for p in('parado','andando','ataque')}
def comum_(y,E): i,_=desenho.foto(desenho.m('zombie','zombie/zombie'),y,esc=E,L=1700,pitch=10); return i,(abs(i-FUNDO).max(-1)>1)
L_=lambda ims,ls:(ims,ls,int(max(np.ptp(np.where(k)[0]) for _,k in ims))+82)
for v in 'ghi': m=M_[v,'parado'][0]; a,b=medidas(m); print(v,conta(m),'peças',np.round((b-a)/16,1))
salva(AQUI+'/zumbi-nojento-3-versoes.png',[L_([comum_(y,7)]+[F(M_[v,'parado'],y,7) for v in 'ghi'],['comum']+[N[v]+l for v in 'ghi']) for y,l in((0,''),(35,': 3/4'),(90,': lado'),(205,': costas'))])
salva(AQUI+'/zumbi-nojento-poses.png',[L_([F(M_[v,p],y,6.5) for p,y in(('andando',35),('andando',90),('ataque',35),('ataque',90))],[N[v]+': andando','andando, lado','atacando','atacando, lado']) for v in 'ghi'])
mu=pronto('deserto_a',deserto.a()); x=[comum_(35,6)]+[F(M_[v,'parado'],35,6) for v in 'ghi']+[F(mu,35,6),F(AI.BASE,35,6)]; n=['comum']+[N[v] for v in 'ghi']+['Múmia','Afogado Inchado']
salva(AQUI+'/zumbi-nojento-juntos.png',[L_(x,n),L_([preta(k) for k in x],n)])
