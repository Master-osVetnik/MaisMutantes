#!/usr/bin/env python3
"""Creeper de quatro patas de aranha e Enderman que levita blocos, com corpo mais mutante (25/12/2026). Sem espinhos. Uso: opcoes5.py <pasta>"""
from desenho import *
import opcoes4; from opcoes4 import cabeca,tronco,peca,O_
from opcoes import bloco
N={}
def nome(k,orig,leg):
    def d(f): N[k]=(f,orig,leg); return f
    return d
CR=('creeper','creeper/creeper'); EN=('enderman','enderman/enderman')
# ================= CREEPER
def perna(x,y,z,yaw,l1,ang,g,pe,t2=-10):
    """coxa sobe para fora, canela desce até o chão"""
    a=np.radians(ang); jy,jz=l1*np.cos(a),l1*np.sin(a); h=pe*.62; l2=(24-h-(y+jy))/np.cos(np.radians(t2))
    fz=jz+l2*np.sin(np.radians(t2))
    return pc((x,y,z),(0,yaw,0),1,peca('body',(g/8,(l1+g*.35)/12,g/4),(0,0,0),(ang,0,0)),peca('body',(g*.92/8,(l2+g*.4)/12,g*.92/4),(0,jy-g*.4,jz),(t2,0,0)),peca('right_front_leg',(pe/4,h/6,pe/4*1.1),(0,24-h-y,fz-.6)))
def patas(t,d,y,**k):
    for sx in(-1,1):
        for sz in(-1,1): poe(t,perna(sx*d,y,sz*d*.8+1,(-sx*48 if sz<0 else -sx*132),**k))
    return t
@nome('creeper_g',CR,'Creeper G: corpo em pé, patas de aranha')
def _():
    t=pc((0,0,0),(0,0,0),1.6); poe(t,tronco((11,19,8.5),(0,-4,1),(0,0,0)),cabeca(12,(0,-8.4,-.6),(6,0,0)))
    return patas(t,3.4,12,l1=11,ang=-122,g=4.6,pe=6.4)
@nome('creeper_h',CR,'Creeper H: baixo e largo, cabeça enorme')
def _():
    t=pc((0,0,0),(0,0,0),1.6); poe(t,tronco((14.5,12,12.5),(0,5,1),(0,0,0)),cabeca(15,(0,-.6,-2.4),(6,0,0)))
    return patas(t,5,14,l1=12,ang=-128,g=5.8,pe=7.6)
@nome('creeper_i',CR,'Creeper I: alto, pendurado nas patas compridas')
def _():
    t=pc((0,0,0),(0,0,0),1.45); poe(t,tronco((12,17,9.5),(0,-14,1.4),(10,0,0)),cabeca(12,(0,-16.6,-3),(10,0,0)))
    return patas(t,4,-1,l1=13,ang=-124,g=4.6,pe=6.4,t2=-14)
# ================= ENDERMAN
E_=m('enderman','enderman/enderman'); OL=m('enderman','enderman/enderman_eyes',luz=1)
def pe_(n,e,p=(0,0,0),r=(0,0,0),o=E_):
    k=copia(o,n); k['e']=(1,1,1); k['f']={}; v=np.concatenate([q[:,:3] for _,q in k['q']]); a,b=v.min(0),v.max(0)
    k['r']=[0,0,0]; k['e']=tuple(e); k['p']=[-(a[0]+b[0])/2*e[0],-a[1]*e[1],-(a[2]+b[2])/2*e[2]]; return pc(p,r,1,k)
def cab(l,p,r):
    e=l/8; return pc(p,r,1,pe_('head',(e,e,e),(0,-l/2,0)),pc((0,-l/2,0),(0,0,0),1.015,pe_('head',(e,e,e),o=OL)))
def braco(x,y,z,sx,g,l1,l2,mao,ab,rx,cot):
    """braço em duas partes com mão grande de três dedos grossos"""
    M=pc((0,l2,0),(0,0,0),1,pe_('body',(mao/8,mao*.8/12,mao*.8/4)),*[pe_('right_arm',(mao*.14,mao*.6/30,mao*.14),((i-1)*mao*.34,mao*.74,-mao*.12)) for i in range(3)])
    return pc((x,y,z),(rx,0,-sx*ab),1,pe_('right_arm',(g/2,l1/30,g/2)),pc((0,l1-g*.3,0),(cot,0,sx*ab*.7),1,pe_('right_arm',(g/2*1.15,l2/30,g/2*1.15)),M))
BL=(('b:grass_block_side','b:grass_block_top*7fb24a'),('b:end_stone','b:end_stone'),('b:mycelium_side','b:mycelium_top'),('b:sand','b:sand'),('b:podzol_side','b:podzol_top'),('b:stone','b:stone'),('b:pumpkin_side','b:pumpkin_top'))
def roda_(t,n,rx,rz,y,tam,fase=.5,incl=0):
    for i in range(n): a=i*2*np.pi/n+fase; la,to=BL[i%len(BL)]; poe(t,bloco(tam[i%len(tam)],(np.sin(a)*rx,y+np.cos(a)*incl,np.cos(a)*rz),(7*(-1)**i,i*33,8*(-1)**i),la,to))
@nome('enderman_c1',EN,'Enderman C1: ombros largos, braços até o chão')
def _():
    t=pc((0,0,0),(0,0,0),1.25); poe(t,pe_('body',(1.1,.8,1.5),(0,-12,0)),pe_('body',(2.4,1.05,2.5),(0,-22.5,-2),(16,0,0)),cab(10,(0,-20.5,-6.6),(6,0,0)))
    for sx in(-1,1): poe(t,pe_('right_leg',(1.9,28/30,1.9),(sx*3,-4,0)),braco(sx*11.2,-21,-3,sx,4.4,17,17,7,9,-10,-16))
    roda_(t,6,23,19,-24,(7.5,6,7),incl=3); return t
@nome('enderman_c2',EN,'Enderman C2: flutuando, com a terra embaixo dele')
def _():
    t=pc((0,0,0),(0,0,0),1.25); poe(t,pe_('body',(1.7,1.0,1.9),(0,-23,0),(6,0,0)),cab(10.5,(0,-22.4,-1.6),(8,0,0)))
    for sx in(-1,1): poe(t,pe_('right_leg',(1.8,18/30,1.8),(sx*3,-12.4,1),(16 if sx<0 else 30,0,-sx*3)),braco(sx*8.4,-21.6,0,sx,3.8,13,13,6.4,62,-14,-24))
    poe(t,bloco(12,(0,17.6,2),(0,18,0)),bloco(8,(-9.6,19,-2),(6,40,4),*BL[1]),bloco(8.5,(9.4,18.4,0),(-5,-24,6),*BL[4]),bloco(7,(1,19.6,-9),(5,60,-4),*BL[5])); roda_(t,5,22,17,-20,(6.5,5.5),fase=.2,incl=-6); return t
@nome('enderman_c3',EN,'Enderman C3: corpo separado no ar, no meio do teleporte')
def _():
    t=pc((0,0,0),(0,0,0),1.25); P='b:magenta_concrete'; Q='b:purple_concrete'
    def luz(p,l,a=.9): return pc(p,(0,0,0),1,bl(P,l*.5,1.2,l*.5,luz=1,a=a),*[bl((P,Q)[i%2],1.1,1.1,1.1,p=(np.sin(i*2.4)*l*.62,-1.4+i%3*1.4,np.cos(i*2.4)*l*.5),r=(20*i,30*i,0),luz=1) for i in range(6)])
    poe(t,cab(11,(0,-26.4,-1),(4,8,0)),luz((0,-24.4,0),8),pe_('body',(2.1,.72,2.2),(0,-22.4,0),(4,0,0)),luz((0,-12.4,0),9),pe_('body',(1.4,.42,1.7),(1,-10.4,0),(0,-8,0)))
    for sx in(-1,1):
        poe(t,pe_('right_arm',(2.1,13/30,2.1),(sx*12,-22,0),(-6,0,-sx*12)),luz((sx*15.4,-6.6,-1.6),5),pc((sx*17,-4.4,-3),(-26,0,-sx*8),1,pe_('right_arm',(2.5,10/30,2.5)),pe_('body',(.95,.5,1.7),(0,9,0)),*[pe_('right_arm',(.95,.14,.95),((i-1)*2.5,14.6,-1)) for i in range(3)]))
        poe(t,pe_('right_leg',(1.9,12/30,1.9),(sx*3.2+(1 if sx>0 else 0),-4,0)),luz((sx*3.4,9.8,0),4.4),pe_('right_leg',(2.1,12.6/30,2.1),(sx*3.6,11.4,-.6)))
    roda_(t,5,25,18,-10,(7,6),fase=.9,incl=5); return t
if __name__=='__main__':
    sai=sys.argv[1]
    for k,(f,o,l) in N.items(): linha(m(*o),f(),k,sai,tam=1.4)
    for b in('creeper','enderman'): folha(sai,f'opcoes5-{b}.png',[(f'{sai}/{k}.png',N[k][2]) for k in N if k.startswith(b)])
