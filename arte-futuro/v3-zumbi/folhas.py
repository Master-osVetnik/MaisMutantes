#!/usr/bin/env python3
"""Uso: source ambiente.sh; $PY folhas.py. Refaz todas as imagens desta pasta."""
from comum import *
import zumbi,afogado,deserto
assert os.path.basename(AQUI)=='v3-zumbi',AQUI
MOD_=dict(zumbi=zumbi,afogado=afogado,deserto=deserto)
NOME=dict(zumbi=('Zumbi',('Arrombador','Coveiro','Comilão')),afogado=('Afogado',('Âncora','Escafandrista','Náutilo')),deserto=('Zumbi do Deserto',('Múmia','Guardião do templo','Andarilho')))
MELHOR=dict(zumbi='c',afogado='b',deserto='b')
f=lambda m,y,E:foto(m,y,E,1500)
def comum_(q,y,E):
    t=dict(zumbi=lambda:desenho.m('zombie','zombie/zombie'),deserto=lambda:desenho.m('husk','zombie/husk',1.0625),afogado=lambda:desenho.pc((0,0,0),(0,0,0),1,desenho.m('drowned','zombie/drowned'),desenho.m('drowned#outer','zombie/drowned_outer_layer')))[q]()
    i,_=desenho.foto(t,y,esc=E,L=1500,pitch=10); return i,(abs(i-FUNDO).max(-1)>1)
def alt(ims): return int(max(np.ptp(np.where(k)[0]) for _,k in ims))+82
def linha(ims,ls): return ims,ls,alt(ims)
P_={}; A_={}
for q,mo in MOD_.items():
    for v in 'abc':
        P_[q+v]=pronto(f'{q}_{v}',getattr(mo,v)()); A_[q+v]=pronto(f'{q}_{v}',getattr(mo,v)('ataque')); m=P_[q+v][0]; a,b=medidas(m)
        print(q,v,conta(m),'peças; blocos com tudo (largura, altura, comprimento)',np.round((b-a)/16,1))
    n=NOME[q]; salva(f'{AQUI}/{q}-3-versoes.png',[linha([comum_(q,y,7)]+[f(P_[q+v],y,7) for v in 'abc'],['comum']+[f'{v.upper()}, {x}'+('' if y==0 else ': '+l) for v,x in zip('abc',n[1])]) for y,l in((0,'frente'),(35,'3/4'),(90,'lado'),(205,'costas'))])
salva(f'{AQUI}/poses-de-ataque.png',[linha([f(A_[q+v],35,6) for v in 'abc'],[f'{NOME[q][0].split()[-1]} {v.upper()}, {x}' for v,x in zip('abc',NOME[q][1])]) for q in MOD_])
salva(f'{AQUI}/silhuetas.png',[linha([preta(comum_(q,35,4.5))]+[preta(f(P_[q+v],y,4.5)) for v in 'abc' for y in(0,35)],['comum']+[f'{v.upper()}: {l}' for v in 'abc' for l in('frente','3/4')]) for q in MOD_])
salva(f'{AQUI}/os-tres-juntos.png',[linha([f(P_[q+MELHOR[q]],y,8) for q in MOD_],[f'{NOME[q][0]} {MELHOR[q].upper()}, '+NOME[q][1]['abc'.index(MELHOR[q])] for q in MOD_] if y else ['']*3) for y in(35,)])
