#!/usr/bin/env python3
"""Enderman C3 (corpo separado no ar) com uma grossura só e sem mãos, como o original (25/12/2026). Uso: opcoes6.py <pasta>"""
from desenho import *
from opcoes5 import E_,OL,cab,roda_
N={}
def nome(k,leg):
    def d(f): N[k]=(f,leg); return f
    return d
K=1.3; P='b:magenta_concrete'; Q='b:purple_concrete'
def fatia(n,de,ate,p=(0,0,0),r=(0,0,0),comp=1):
    """fatia de uma peça do Enderman na grossura original: de/ate de 0 a 1, com o topo da fatia em p"""
    k=corta(copia(E_,n),de,ate); k['f']={}; k['e']=(1,1,1); v=np.concatenate([q[:,:3] for _,q in k['q']]); a,b=v.min(0),v.max(0); f=(ate-de)*comp
    k['r']=[0,0,0]; k['e']=(K,K*f,K); k['p']=[-(a[0]+b[0])/2*K,-a[1]*K*f,-(a[2]+b[2])/2*K]; return pc(p,r,1,k),(b[1]-a[1])*K*f
def brilho(l,z,v,s=0):
    """pontinhos roxos do teleporte no vão entre dois pedaços"""
    return [bl((P,Q)[(i+s)%2],.9,.9,.9,p=(np.sin(i*2.4+s)*l*.5,v*(.2+.6*((i*.37+s*.2)%1)),np.cos(i*2.4+s)*z*.5),r=(20*i,33*i,0),luz=1) for i in range(5 if l<4 else 11)]
def membro(n,p,r,cortes,vao,desvio=(),comp=1,dobra=()):
    """braço ou perna reta em pedaços; desvio: (x,z) de cada pedaço; dobra: giro de cada pedaço"""
    o=pc(p,r); y=0
    for i,(a,b) in enumerate(zip(cortes,cortes[1:])):
        dx,dz=desvio[i] if i<len(desvio) else (0,0); f,h=fatia(n,a,b,(dx,y,dz),dobra[i] if i<len(dobra) else (0,0,0),comp); poe(o,f); y+=h
        if i<len(cortes)-2: poe(o,pc((dx*.5,y,dz*.5),(0,0,0),1,*brilho(2.6,2.6,vao,i))); y+=vao
    return o
def corpo(p,cortes,vao,desvio=()):
    o=pc(p); y=0
    for i,(a,b) in enumerate(zip(cortes,cortes[1:])):
        dx,dz=desvio[i] if i<len(desvio) else (0,0); f,h=fatia('body',a,b,(dx,y,dz)); poe(o,f); y+=h
        if i<len(cortes)-2: poe(o,pc((0,y,0),(0,0,0),1,*brilho(9,4,vao,i))); y+=vao
    return o
@nome('enderman_c4','Enderman C4: igual ao original, cortado em pedaços')
def _():
    t=pc((0,0,0),(0,0,0),1.25); poe(t,cab(10.4,(0,-33.4,0),(0,0,0)),pc((0,-33,0),(0,0,0),1,*brilho(8,5,2.4)),corpo((0,-30.4,0),(0,.5,1),2.6,((0,0),(1.6,0))))
    for sx in(-1,1): poe(t,membro('right_arm',(sx*7.4,-30,0),(0,0,-sx*3),(0,.32,.66,1),2.6,((0,0),(sx*1.4,-.8),(-sx*.4,0))),membro('right_leg',(sx*2.6,-10,0),(0,0,0),(0,.34,.68,1),2.4,((0,0),(sx*1.0,-.8),(0,0)),comp=.75))
    roda_(t,5,20,16,-14,(7,6),fase=.9,incl=5); return t
@nome('enderman_c5','Enderman C5: braços abertos, pedaços bem afastados')
def _():
    t=pc((0,0,0),(0,0,0),1.2); poe(t,cab(10.4,(0,-37,-.6),(4,8,0)),pc((0,-36.4,0),(0,0,0),1,*brilho(8,5,4)),corpo((0,-32,0),(0,.36,.7,1),3.4,((0,0),(-1.8,0),(1.2,0))))
    for sx in(-1,1): poe(t,membro('right_arm',(sx*9,-31,0),(-10,0,-sx*42),(0,.25,.5,.75,1),3.6,((0,0),(sx*1,0),(-sx*.6,-1),(sx*1.2,0)),dobra=((0,0,0),(0,0,sx*8),(0,0,sx*16),(0,0,sx*24))),membro('right_leg',(sx*2.8,-7.4,0),(0,0,-sx*3),(0,.3,.64,1),3,((0,0),(sx*1.4,-1),(0,0)),comp=.62))
    roda_(t,6,25,18,-18,(7.5,6,7),fase=.4,incl=5); return t
@nome('enderman_c6','Enderman C6: gigante flutuando, com pernas se desfazendo')
def _():
    t=pc((0,0,0),(0,0,0),1.2); poe(t,cab(10.4,(0,-39,-1),(8,0,0)),pc((0,-38.4,0),(0,0,0),1,*brilho(8,5,2.6)),corpo((0,-35.6,0),(0,.55,1),3,((0,0),(1.4,0))))
    for sx in(-1,1): poe(t,membro('right_arm',(sx*7.8,-35,0),(-24,0,-sx*14),(0,.3,.62,1),3,((0,0),(sx*1.2,0),(0,-.8)),comp=1.15),membro('right_leg',(sx*2.8,-14.4,0),(10 if sx<0 else 20,0,-sx*3),(0,.4,.7,.88,1),2.8,((0,0),(sx*.8,0),(-sx*.8,0),(sx*.6,0)),comp=.72))
    roda_(t,7,22,17,2,(8,6.5,7.2),fase=.2,incl=5); return t
if __name__=='__main__':
    sai=sys.argv[1]
    for k,(f,l) in N.items(): linha(m('enderman','enderman/enderman'),f(),k,sai,tam=1.4)
    folha(sai,'opcoes6-enderman.png',[(f'{sai}/{k}.png',N[k][1]) for k in N])
