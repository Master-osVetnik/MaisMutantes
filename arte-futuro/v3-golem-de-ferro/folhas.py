#!/usr/bin/env python3
"""Uso: VENV=<venv com numpy>; source ambiente.sh; $PY folhas.py. Refaz as três imagens desta pasta. O D1 vem de opcoes3.py, sem mudança."""
from comum import *
import golem
from opcoes3 import N as N3
assert os.path.basename(AQUI)=='v3-golem-de-ferro',AQUI
f=lambda m,y,E:foto(m,y,E,1700)
def antigo(t,y,E): i,_=desenho.foto(t,y,esc=E,L=1700,pitch=10); return i,(abs(i-FUNDO).max(-1)>1)
D1=N3['ferro_d1'][0](); COM=desenho.m('iron_golem','iron_golem/iron_golem'); JOG=desenho.m('player','player/wide/steve',.9375)
v=np.concatenate([q[1] for q in desenho.faces(D1)]); print('D1 blocos (l,a,p)',np.round(np.ptp(v,axis=0)/16,2),'faces/6',len(list(desenho.faces(D1)))/6)
PA={k:pronto('ferro_'+k,getattr(golem,k)()) for k in 'efg'}; AT={k:pronto('ferro_'+k,getattr(golem,k)('ataque')) for k in 'efg'}
for k in 'efg': a,b=medidas(PA[k][0]); print(k,conta(PA[k][0]),np.round((b-a)/16,2),'ataque',np.round(np.ptp(np.array(medidas(AT[k][0])),axis=0)/16,2))
NOME=dict(e='Punhão',f='Quatro Apoios',g='Muralha')
def linha(ims,ls,extra=95): return ims,ls,int(max(np.ptp(np.where(k)[0]) for _,k in ims))+extra
E=6
salva(AQUI+'/golem-de-ferro-comparacao.png',[linha([antigo(JOG,y,E),antigo(COM,y,E),antigo(D1,y,E)]+[f(PA[k],y,E) for k in 'efg'],['jogador','comum','D1'+l,'E','F','G'] if y==0 else ['','','D1'+l,'E','F','G']) for y,l in((0,''),(35,''),(90,' de lado'),(205,' de costas'))])
salva(AQUI+'/golem-de-ferro-poses.png',[linha([f(d[k],y,E) for k in 'efg'],[f'{k.upper()}, {NOME[k]}' if not t else f'{k.upper()} {t}' for k in 'efg']) for d,y,t in((PA,35,''),(AT,35,'atacando'),(AT,0,'de frente'),(AT,90,'de lado'))])
salva(AQUI+'/silhuetas.png',[linha([preta(antigo(COM,y,4.5)),preta(antigo(D1,y,4.5))]+[preta(f(PA[k],y,4.5)) for k in 'efg'],['comum','D1','E','F','G'] if y==0 else ['']*5) for y in(0,35,90)])
