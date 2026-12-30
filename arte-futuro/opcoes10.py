#!/usr/bin/env python3
"""Enderman C8 com núcleo roxo e muito mais partículas (25/12/2026). Uso: opcoes10.py <pasta>"""
from desenho import *
from opcoes6 import fatia,P,Q
from opcoes9 import corpo
N={}
def nome(k,leg):
    def d(f): N[k]=(f,leg); return f
    return d
CY=-19.   # meio do tronco
def nucleo(p,l):
    return pc(p,(0,0,0),1,pc((0,0,0),(35,45,0),1,bl('b:pink_concrete',l*.5,luz=1)),pc((0,0,0),(20,20,30),1,bl(P,l*.74,luz=1,a=.6)),pc((0,0,0),(45,10,45),1,bl('b:purple_stained_glass',l,luz=1,a=.5)))
def nuvem(n,centro,raio,seed=3,sobe=0):
    """partículas do portal: mais densas perto do centro, algumas subindo"""
    r=np.random.default_rng(seed); o=pc(centro)
    for i in range(n):
        v=r.normal(size=3); v/=np.linalg.norm(v); d=r.uniform(.35,1)**.8; x,y,z=v*d*np.array(raio); l=r.choice([.7,1,1.4]); poe(o,bl((P,Q,'b:purple_concrete')[i%3],l,p=(x,y-sobe*r.uniform(),z),r=tuple(r.uniform(0,90,3)),luz=1))
    return o
@nome('enderman_n1','Núcleo 1: aceso dentro do peito, partículas em volta')
def _():
    t=corpo(None,l=14); poe(t,nucleo((0,CY-1.4,-1.2),7.4),nuvem(70,(0,CY,0),(15,20,12))); return t
@nome('enderman_n2','Núcleo 2: tronco vazado, núcleo flutuando no meio')
def _():
    t=corpo(None,l=14); t['f']['n0']=pc(); y=CY-7.8
    poe(t,fatia('body',0,.2,(0,y,0))[0],fatia('body',.8,1,(0,y+15.6*.8,0))[0],*[fatia('right_arm',.1,.35,(sx*3.9,y+2.6,0))[0] for sx in(-1,1)],nucleo((0,CY,0),6.2),nuvem(26,(0,CY,0),(6,6,7),5),nuvem(60,(0,CY,0),(16,22,13))); return t
@nome('enderman_n3','Núcleo 3: sem tronco, o núcleo segura as partes')
def _():
    t=corpo(None,l=14); t['f']['n0']=pc(); poe(t,nucleo((0,CY,0),11.5),nuvem(80,(0,CY,0),(10,10,9),7),nuvem(60,(0,CY,0),(18,24,14))); return t
if __name__=='__main__':
    sai=sys.argv[1]
    for k,(f,l) in N.items(): linha(m('enderman','enderman/enderman'),f(),k,sai,tam=1.4)
    folha(sai,'opcoes10-enderman.png',[(f'{sai}/{k}.png',N[k][1]) for k in N])
