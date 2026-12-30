#!/usr/bin/env python3
"""Creeper mais monstrengo (25/12/2026), sem espinhos. Uso: opcoes4.py <pasta>"""
from desenho import *
C='creeper/creeper'; N={}
def nome(k,leg):
    def d(f): N[k]=(f,leg); return f
    return d
O_=m('creeper',C)
def peca(n,e,p=(0,0,0),r=(0,0,0),de=None,ate=None):
    """peça do creeper com o centro de cima em p"""
    k=copia(O_,n)
    if de is not None: k=corta(k,de,ate)
    k['e']=(1,1,1); v=np.concatenate([q[:,:3] for _,q in k['q']]); a,b=v.min(0),v.max(0)
    k['r']=[0,0,0]; k['e']=tuple(e); k['p']=[-(a[0]+b[0])/2*e[0],-a[1]*e[1],-(a[2]+b[2])/2*e[2]]
    return pc(p,r,1,k)
def cabeca(l,p,r,abre=0,luz=0):
    """abre: graus da mandíbula; a divisão é logo acima da boca do rosto dele"""
    e=l/8; h=5/8
    if not abre: return pc(p,r,1,peca('head',(e,e,e),(0,-l/2,0)))
    cima=peca('head',(e,e*h,e),(0,-l/2,0),de=0,ate=h); y=-l/2+l*h
    baixo=pc((0,y,l*.42),(abre,0,0),1,peca('head',(e*.98,e*(1-h),e*.98),(0,0,-l*.42),de=h,ate=1),bl('b:black_concrete',l*.8,.3,l*.8,p=(0,-.12,-l*.42)))
    o=pc(p,r,1,cima,baixo,bl('b:black_concrete',l*.8,.3,l*.8,p=(0,y+.12,0)),bl('b:black_concrete',l*.8,l*.3,l*.3,p=(0,y+l*.12,l*.24)))
    if luz: poe(o,bl('b:lime_concrete',l*.36,l*.2,l*.2,p=(0,y+l*.1,l*.02),luz=1))
    return o
def pata(x,z,l,h,topo,ry=0,rz=0):
    """coxa grossa e pé largo, com a sola no chão"""
    return pc((x,0,z),(0,ry,0),1,peca('right_front_leg' if z<0 else 'right_hind_leg',(l/4*.86,(24-topo-h*.5)/6,l/4*.9),(0,topo,0),(0,0,rz),0,.6),peca('right_front_leg' if z<0 else 'right_hind_leg',(l/4*1.12,h/6,l/4*1.25),(0,24-h,-.6)))
def tronco(dim,p,r): return peca('body',(dim[0]/8,dim[1]/12,dim[2]/4),p,r)
@nome('creeper_d','Creeper D: brutamontes curvado')
def _():
    t=pc((0,0,0),(0,0,0),1.6)
    poe(t,tronco((13,12,11),(0,5.4,1.6),(0,0,0)),tronco((16.5,11,12),(0,-3.4,-2.4),(24,0,0)),cabeca(12,(0,-3.4,-9.4),(8,0,0)))
    for sx in(-1,1): poe(t,pata(sx*7,-5.6,7,5,11,sx*-14),pata(sx*6.6,6.4,7,5,12,sx*14))
    return t
@nome('creeper_e','Creeper E: fera de quatro patas')
def _():
    t=pc((0,0,0),(0,0,0),1.7)
    poe(t,tronco((14,19,11),(0,3,-9),(0,0,0)) if 0 else pc((0,8.4,-8.6),(84,0,0),1,tronco((14,20,11.5),(0,0,0),(0,0,0))),tronco((15.5,10,12),(0,.4,-6),(14,0,0)),cabeca(12.5,(0,1,-14.6),(4,0,0)))
    for sx in(-1,1): poe(t,pata(sx*7.6,-6.4,7.4,5,8,sx*-12),pata(sx*6.8,8.6,6.8,5,10,sx*12))
    return t
@nome('creeper_f','Creeper F: inchado, parece que vai estourar')
def _():
    t=pc((0,0,0),(0,0,0),1.6)
    poe(t,tronco((18,17,16),(0,1.4,1),(0,0,0)),tronco((14.5,20,12.5),(0,-.6,1),(0,0,0)),tronco((15,14,18.4),(0,3,1),(0,0,0)),cabeca(13,(0,-3.6,-5.4),(6,0,0)))
    for sx in(-1,1): poe(t,pata(sx*7.4,-6,7,5,15,sx*-16),pata(sx*7.2,7.6,7,5,15,sx*16))
    return t
if __name__=='__main__':
    sai=sys.argv[1]
    for k,(f,l) in N.items(): linha(m('creeper',C),f(),k,sai,tam=1.4)
    folha(sai,'opcoes4-creeper.png',[(f'{sai}/{k}.png',N[k][1]) for k in N])
