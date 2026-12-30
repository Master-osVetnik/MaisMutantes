#!/usr/bin/env python3
"""Enderman C8 com cabeça nova (25/12/2026). Uso: opcoes9.py <pasta>"""
from desenho import *
from opcoes5 import pe_,OL,roda_
from opcoes6 import brilho,P,Q
import opcoes8
N={}
def nome(k,leg):
    def d(f): N[k]=(f,leg); return f
    return d
def cabeca(l,p,r,abre=0,meio=()):
    """cabeça inteira do jogo: a de fora e a de dentro (o queixo); abre: vão da boca, como ele faz quando fica bravo"""
    e=l/8; h=pe_('hat',(e,e,e),(0,-l/2+e*.5,0)); poe(h,bl('b:black_concrete',l*.9,l*(.3 if abre else .9),l*.9,p=(0,l*(.76 if abre else .46),0))); c=pe_('head',(e,e,e),(0,-l/2-abre,0)); o=pc((0,-l/2-abre,0),(0,0,0),1,pe_('head',(e*1.01,e*1.01,e*1.02),o=OL)); return pc(p,r,1,h,c,o,*meio)
def corpo(cab,l=10.4,r=(4,8,0),**k):
    """o corpo do C8, trocando só a cabeça"""
    velho=opcoes8.cab; opcoes8.cab=lambda _l,p,_r: cabeca(l,(p[0],p[1]+5.2-l/2,p[2]),r,**k) if cab is None else cab((p[0],p[1]+5.2,p[2]),r)
    try: t=opcoes8.ender(4,4.4,4,(-24,0,58),(-24,0,-58),(0,0,3),(0,0,-3),lb=.95)
    finally: opcoes8.cab=velho
    roda_(t,6,31,20,-20,(7.5,6,7),fase=.5236,incl=4); return t
@nome('enderman_h1','Enderman C8, cabeça 1: a mesma, bem maior')
def _(): return corpo(None,l=16)
@nome('enderman_h2','Enderman C8, cabeça 2: boca aberta com luz roxa, como no jogo quando fica bravo')
def _(): return corpo(None,l=13,abre=4.2,meio=(bl(P,9.6,3.6,9.6,p=(0,2.9,0),luz=1),))
@nome('enderman_h3','Enderman C8, cabeça 3: dividida em duas, com uma pérola do End no meio')
def _():
    def c(p,r):
        l=13; e=l/8; o=pc((p[0],p[1]-l,p[2]),r)
        for tx,luz,k in(('enderman/enderman',0,1),('enderman/enderman_eyes',1,1.012)):
            b=copia(m('enderman',tx,luz=luz),'head'); b['f']={}; v=np.concatenate([q[:,:3] for _,q in b['q']]); a,z=v.min(0),v.max(0)
            for d,at,y in((0,.62,-4.6),(.62,1,l*.62)):
                if luz and d: continue
                f=corta(copy.deepcopy(b),d,at); f['r']=[0,0,0]; f['e']=(e*k,e*(at-d),e*k); f['p']=[-(a[0]+z[0])/2*e*k,y-a[1]*e*(at-d),-(a[2]+z[2])/2*e*k]; poe(o,f)
        poe(o,bl('b:black_concrete',l*.95,l*.34,l*.95,p=(0,l*.62,0),ay=0))
        poe(o,pc((0,l*.62-2.3,-1),(0,0,0),1,it('ender_pearl',8,luz=1)),pc((0,l*.62-2.3,-1),(0,90,0),1,it('ender_pearl',8,luz=1)),pc((0,l*.62-4.4,0),(0,0,0),1,*brilho(11,10,4.4))); return o
    return corpo(c)
@nome('enderman_h4','Enderman C8, cabeça 4: maior, com coroa de olhos do End girando')
def _():
    olhos=[pc((np.sin(a)*11,-9.6,np.cos(a)*11),(0,np.degrees(a),0),1,it('ender_eye',5.6,luz=1)) for a in(i*np.pi/3+np.pi for i in range(6))]; return corpo(None,l=13,meio=olhos)
if __name__=='__main__':
    sai=sys.argv[1]
    for k,(f,l) in N.items(): linha(m('enderman','enderman/enderman'),f(),k,sai,tam=1.4)
    folha(sai,'opcoes9-enderman.png',[(f'{sai}/{k}.png',N[k][1]) for k in N])
