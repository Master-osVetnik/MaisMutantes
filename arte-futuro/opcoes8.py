#!/usr/bin/env python3
"""Enderman em seis partes inteiras (cabeça, tronco, 2 braços, 2 pernas), soltas do corpo (25/12/2026). Uso: opcoes8.py <pasta>"""
from desenho import *
from opcoes5 import cab,roda_
from opcoes6 import fatia,brilho
N={}
def nome(k,leg):
    def d(f): N[k]=(f,leg); return f
    return d
def junta(p,l,z,v,r=(0,0,0),s=0): return pc(p,r,1,*brilho(l,z,v,s))
def ender(vc,vb,vp,bd,be,pd,pe,lb=1,lp=.8,rc=(0,0,0),alto=0):
    """vc/vb/vp: vãos do pescoço, dos ombros e do quadril; bd/be/pd/pe: giros de braço e perna; lb/lp: comprimento; alto: quanto flutua"""
    t=pc((0,0,0),(0,0,0),1.25); hp=39*lp; topoP=24-alto-hp; base=topoP-vp; topoT=base-15.6
    poe(t,fatia('body',0,1,(0,topoT,0))[0],cab(10.4,(0,topoT-vc-5.2,0),rc),junta((0,topoT-vc,0),8,5,vc))
    for sx,b,p in((-1,bd,pd),(1,be,pe)):
        x=sx*(5.2+vb+1.3); poe(t,pc((x,topoT+.6,0),b,1,fatia('right_arm',0,1,comp=lb)[0]),junta((sx*(5.2+vb),topoT+3.6,0),2.4,2.6,vb,r=(0,0,sx*90),s=1))
        poe(t,pc((sx*2.8,topoP,0),p,1,fatia('right_leg',0,1,comp=lp)[0]),junta((sx*2.8,base,0),2.6,2.6,vp,s=2))
    return t
@nome('enderman_c7','Enderman C7: seis partes, em pé')
def _(): return roda_(t:=ender(3,3,3,(0,0,3),(0,0,-3),(0,0,0),(0,0,0)),5,22,17,-14,(7,6),fase=0,incl=5) or t
@nome('enderman_c8','Enderman C8: braços abertos, erguendo os blocos')
def _(): return roda_(t:=ender(4,4.4,4,(-24,0,58),(-24,0,-58),(0,0,3),(0,0,-3),lb=.95,rc=(4,8,0)),6,31,20,-20,(7.5,6,7),fase=.5236,incl=4) or t
@nome('enderman_c9','Enderman C9: flutuando, braços compridos, partes mais afastadas')
def _(): return roda_(t:=ender(5,5,5,(-16,0,14),(-16,0,-14),(10,0,4),(20,0,-4),lb=1.15,lp=.7,rc=(8,0,0),alto=9),6,23,17,15,(8,6.5,7.2),fase=.5236,incl=3) or t
if __name__=='__main__':
    sai=sys.argv[1]
    for k,(f,l) in N.items(): linha(m('enderman','enderman/enderman'),f(),k,sai,tam=1.4)
    folha(sai,'opcoes8-enderman.png',[(f'{sai}/{k}.png',N[k][1]) for k in N])
