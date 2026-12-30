#!/usr/bin/env python3
"""Esqueleto Wither Mutante mago: versão 2 polida, só com texturas do Minecraft (lidas do jogo). Uso: meio3.py <pasta> <referências .rgba>"""
import sys,os,numpy as np
from gerar import png,ret,rot
from modelos import P
sai,ref=sys.argv[1:]; os.makedirs(sai,exist_ok=True)
le=lambda n,w: np.fromfile(f'{ref}/{n}.rgba',np.uint8).reshape(-1,w,4).astype(float)
T=np.zeros((112,64,4)); T[:32]=le('wither_skeleton',64); T[32:96]=le('wither',64); T[96:,:16]=le('nether_star',16)
# peça: canto, tamanho no modelo, uv e tamanho original na textura (t0), para poder esticar
def K(x,y,z,w,h,d,uv,t0): return dict(p=(x,y,z),t=(w,h,d),uv=uv,t0=t0)
def cab(l=8,cy=0): return K(-l/2,cy-l,-l/2,l,l,l,(0,32),(8,8,8))
def espinha(x,y,z,w,h,d): return K(x,y,z,w,h,d,(0,54),(3,10,3))
def costela(y,w): return K(-w/2,y,-1.6,w,2,3.2,(24,54),(11,2,2))
def barra(x,y,z,w,h,d): return K(x,y,z,w,h,d,(0,48),(20,3,3))
def osso(e,l): return K(-e/2,-1,-e/2,e,l,e,(40,16),(2,12,2))
def perna(e,l): return K(-e/2,0,-e/2,e,l,e,(0,16),(2,12,2))
def cajado(tipo):
    c=[K(-.8,-12,-.8,1.6,14,1.6,(0,16),(2,12,2)),K(-.8,2,-.8,1.6,14,1.6,(0,16),(2,12,2)),espinha(-1.3,-1.5,-1.3,2.6,4,2.6)]
    if tipo=='caveira': return c+[barra(-2.6,-13,-1.4,5.2,1.5,2.8),cab(4.6,-13)]
    return c+[barra(-4,-13,-1,8,1.5,2),espinha(-4.6,-19,-.9,1.8,6.5,1.8),espinha(2.8,-19,-.9,1.8,6.5,1.8),dict(estrela=1,p=(0,-18,0),l=8)]
def mago(tipo,atq=False):
    bd,be=(-70,-100) if atq else (-50,-28)
    mao=[P('voa',(0,17,0),(-be,0,0),[cab(5.5,2.5)])] if atq else []
    return [P('c',(0,0,0),(4,0,0),[barra(-10,-2.5,-1.8,20,3.4,3.6),espinha(-1.5,.5,-1.5,3,10.5,3),costela(1.8,13),costela(4.6,11),costela(7.4,9),barra(-4,10.2,-1.9,8,2.6,3.8)],
        [P('c1',(4.1,-2.5,-.3),(-4,0,1.5),[cab()]),P('c2',(-4.1,-2.5,-.3),(-4,0,-1.5),[cab()]),
         P('bz',(-9.2,1.5,0),(0,0,30),[],[P('bd',(0,0,0),(bd,0,0),[osso(2.6,12)],[P('caj',(0,10,0),(-bd-4,0,0),[],[P('cj',(0,0,0),(0,0,-27),cajado(tipo))])])]),
         P('be',(9.2,1.5,0),(be,0,-8),[osso(2.6,12)],mao),
         P('rabo',(0,11,1.8),(62,0,0),[K(-1.2,0,-1.2,2.4,5,2.4,(12,54),(3,6,3))])]),
      P('pa',(-2.4,12.4,.9),(0,0,2),[perna(2.6,11.6)]),P('pb',(2.4,12.4,.9),(0,0,-2),[perna(2.6,11.6)])]
def quads(ps,Rm=np.eye(3),t=np.zeros(3)):
    for p in ps:
        t2=t+Rm@np.array(p['p'],float); R2=Rm@rot(p['r']); g=lambda q: R2@np.array(q,float)
        for k in p['c']:
            if 'estrela' in k:
                l=k['l']; x,y,z=k['p']
                for s in(-.3,.3): yield t2+g((x-l/2,y-l/2,z+s)),g((l,0,0)),g((0,l,0)),(0,96,16,16)
                yield t2+g((x,y-l/2,z-l/2)),g((0,0,l)),g((0,l,0)),(0,96,16,16); continue
            (x,y,z),(w,h,d)=k['p'],k['t']; u,v=k['uv']; X,Y,Z=x+w,y+h,z+d
            for f,o,a_,b_ in[('frente',(x,y,z),(w,0,0),(0,h,0)),('tras',(X,y,Z),(-w,0,0),(0,h,0)),('dir',(x,y,Z),(0,0,-d),(0,h,0)),('esq',(X,y,z),(0,0,d),(0,h,0)),('cima',(x,y,Z),(w,0,0),(0,0,-d)),('baixo',(x,Y,Z),(w,0,0),(0,0,-d))]: yield t2+g(o),g(a_),g(b_),ret(f,u,v,*k['t0'])
        yield from quads(p['f'],R2,t2)
def foto(ps,yaw,esc,m,L=480,pitch=8):
    img=np.zeros((L,L,3))+[96,120,140]; zb=np.full((L,L),1e9); V=rot((pitch,0,0))@rot((0,yaw,0))
    for o,a,b,(tu,tv,tw,th) in quads(ps):
        o=V@(o-np.array([0,m,0])); a=V@a; b=V@b; n=np.cross(a,b); n=n/(np.linalg.norm(n)+1e-9); pt=np.array([o,o+a,o+a+b,o+b])[:,:2]*esc+L/2
        x0,y0=np.maximum(np.floor(pt.min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(pt.max(0)).astype(int),L); det=a[0]*b[1]-a[1]*b[0]
        if x1<=x0 or y1<=y0 or abs(det)<1e-6: continue
        yy,xx=np.mgrid[y0:y1,x0:x1]; px=(xx+.5-L/2)/esc-o[0]; py=(yy+.5-L/2)/esc-o[1]
        s=(px*b[1]-py*b[0])/det; t=(a[0]*py-a[1]*px)/det; z=o[2]+s*a[2]+t*b[2]; tx=T[tv+np.clip((t*th).astype(int),0,th-1),tu+np.clip((s*tw).astype(int),0,tw-1)]
        ok=(s>=0)&(s<1)&(t>=0)&(t<1)&(tx[...,3]>100)&(z<zb[y0:y1,x0:x1]-1e-6); luz=1.2 if tv>=96 else .9+.5*abs(n@np.array([.35,-.75,-.55]))
        img[y0:y1,x0:x1][ok]=np.clip(tx[...,:3]*luz,0,255)[ok]; zb[y0:y1,x0:x1][ok]=z[ok]
    return img
for n,t in(('a','caveira'),('b','estrela')):
    for i,(y,atq) in enumerate(((0,False),(32,False),(205,False),(50,True))): f=foto(mago(t,atq),y,10.5,5); png(f'{sai}/{n}{i}.png',np.concatenate([f,np.full(f.shape[:2]+(1,),255)],2))
