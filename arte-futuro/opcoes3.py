#!/usr/bin/env python3
"""Golem de Ferro na linha D, mais forte (25/12/2026). Uso: opcoes3.py <pasta>"""
from desenho import *
from opcoes import G
from opcoes2 import ferro
N={}
def nome(k,leg):
    def d(f): N[k]=(f,leg); return f
    return d
def ombros(t,e,sobe=0):
    """ombro grosso feito com a ponta de cima do próprio braço"""
    o=m('iron_golem',G)
    for sx,n in((-1,'right_arm'),(1,'left_arm')):
        k=corta(copia(o,'right_arm'),0,.26); k['e']=e; k['p']=[11*e[0]+sx*.6,-sobe,0]; k['r']=[0,0,0]; poe(g(t,n),pc((0,0,0),(0,0,sx*7),1,k))
    return t
@nome('ferro_d1','Golem de Ferro D1: mais peito e braço')
def _(): return ombros(ferro((1.8,1.35,1.95),1.5,(1.95,.5,1.95),(2.35,.46,2.35),(1.8,.78,2.0),(0,-7)),(2.3,.3,2.3),1)
@nome('ferro_d2','Golem de Ferro D2: ombros e punhos enormes')
def _(): return ombros(ferro((1.95,1.45,2.15),1.5,(2.2,.52,2.2),(2.9,.5,2.9),(1.9,.76,2.1),(0,-8)),(2.8,.36,2.7),2)
@nome('ferro_d3','Golem de Ferro D3: o mais bruto, levemente curvado')
def _(): return ombros(ferro((2.15,1.55,2.4),1.55,(2.4,.54,2.4),(3.2,.52,3.2),(2.05,.72,2.2),(2.4,-11),postura=9,ry=-10),(3.1,.4,3.0),2.2)
if __name__=='__main__':
    sai=sys.argv[1]
    for k,(f,l) in N.items(): linha(m('iron_golem',G),f(),k,sai,tam=1.4)
    folha(sai,'opcoes3-ferro.png',[(f'{sai}/{k}.png',N[k][1]) for k in N])
