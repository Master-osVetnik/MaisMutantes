#!/usr/bin/env python3
"""Esqueleto Wither Mutante só com peças e texturas do próprio Minecraft (lidas do jogo, nunca copiadas para o mod).
Peça: textura, uv, posição e tamanho como no modelo original. Uso: meio2.py <pasta> <referências .rgba>"""
import sys,os,numpy as np
from gerar import png,ret,rot
from modelos import P
sai,ref=sys.argv[1:]; os.makedirs(sai,exist_ok=True)
le=lambda n,w: np.fromfile(f'{ref}/{n}.rgba',np.uint8).reshape(-1,w,4).astype(float)
T=np.zeros((112,64,4)); T[:32]=le('wither_skeleton',64); T[32:96]=le('wither',64); T[96:,:16]=le('stone_sword',16)
E=lambda x,y,z,w,h,d,u,v: dict(p=(x,y,z),t=(w,h,d),uv=(u,v))              # esqueleto wither
W=lambda x,y,z,w,h,d,u,v: dict(p=(x,y,z),t=(w,h,d),uv=(u,v+32))           # wither
cab_e=lambda: E(-4,-8,-4,8,8,8,0,0)
cab_w=lambda: W(-4,-8,-4,8,8,8,0,0)
cab_wp=lambda: W(-3,-6,-3,6,6,6,32,0)
braco=lambda: E(-1,-1,-1,2,12,2,40,16)
perna=lambda n,x: P(n,(x,12,0),(0,0,0),[E(-1,0,-1,2,12,2,0,16)])
def bracos(x,y): return [P('bd',(-x,y,0),(-38,0,10),[braco()],[P('esp',(0,10,0),(0,0,0),[dict(espada=1,p=(0,0,0),t=(0,16,16),uv=(0,96))])]),P('be',(x,y,0),(-4,0,-8),[braco()])]
ombro=lambda y: W(-10,y,-1.5,20,3,3,0,16)
esq=[P('c',(0,0,0),(0,0,0),[cab_e(),E(-4,0,-2,8,12,4,16,16)],bracos(5,1)+[perna('a',-2),perna('b',2)])]
wit=[P('o',(0,0,0),(0,0,0),[W(-10,3.9,-.5,20,3,3,0,16)],[P('t',(-2,6.9,-.5),(12,0,0),[W(0,0,0,3,10,3,0,22),*[W(-4,y,.5,11,2,2,24,22) for y in(1.5,4,6.5)]],[P('r',(0,10,0),(36,0,0),[W(0,0,0,3,6,3,12,22)])]),P('h',(0,0,0),(0,0,0),[W(-4,-4,-4,8,8,8,0,0)]),P('hd',(-8,4,0),(0,0,0),[W(-4,-4,-4,6,6,6,32,0)]),P('he',(10,4,0),(0,0,0),[W(-4,-4,-4,6,6,6,32,0)])])]
# As duas cabeças são sempre idênticas (pedido do usuário)
def duas(cab): return [P('c1',(5,-2.5,0),(0,0,7),[cab()]),P('c2',(-5,-2.5,0),(0,0,-7),[cab()])]
def corpo_e(cab): return [P('c',(0,0,0),(0,0,0),[E(-4,0,-2,8,12,4,16,16),ombro(-2.5)],duas(cab)+bracos(9,1)+[perna('a',-2),perna('b',2)])]
def corpo_w(cab): return [P('c',(0,0,0),(0,0,0),[ombro(-2.5),W(-1.5,.5,-1.5,3,10,3,0,22),*[W(-5.5,y,-1,11,2,2,24,22) for y in(2,4.5,7)]],[P('q',(3,10.5,0),(0,0,90),[W(-1.5,0,-1.5,3,6,3,12,22)])]+duas(cab)+bracos(9,1)+[perna('a',-2),perna('b',2)])]
a=corpo_e(cab_w); b=corpo_w(cab_w); c=corpo_e(cab_e)
def quads(ps,Rm=np.eye(3),t=np.zeros(3)):
    for p in ps:
        t2=t+Rm@np.array(p['p'],float); R2=Rm@rot(p['r'])
        for k in p['c']:
            (x,y,z),(w,h,d)=k['p'],k['t']; u,v=k['uv']; X,Y,Z=x+w,y+h,z+d; g=lambda q: R2@np.array(q,float)
            if 'espada' in k:      # a espada do jogo, deitada para a frente da mão
                m=.9; q=2**.5/2*m
                for o in(-.4,0,.4): yield t2+g((o,3*m-1.5-16*q+8*q,2*m-24*q+6*q)),g((0,16*q,16*q))*-1+g((0,16*q,16*q))*2-g((0,16*q,16*q))*2,g((0,0,0)),(0,96,16,16) if False else (0,96,16,16)
                continue
            for f,o,a_,b_ in[('frente',(x,y,z),(w,0,0),(0,h,0)),('tras',(X,y,Z),(-w,0,0),(0,h,0)),('dir',(x,y,Z),(0,0,-d),(0,h,0)),('esq',(X,y,z),(0,0,d),(0,h,0)),('cima',(x,y,Z),(w,0,0),(0,0,-d)),('baixo',(x,Y,Z),(w,0,0),(0,0,-d))]: yield t2+g(o),g(a_),g(b_),ret(f,u,v,w,h,d)
        yield from quads(p['f'],R2,t2)
def espada_quads(ps,Rm=np.eye(3),t=np.zeros(3)):
    for p in ps:
        t2=t+Rm@np.array(p['p'],float); R2=Rm@rot(p['r'])
        if p['n']=='esp':      # cabo (canto de baixo à esquerda da figura) na mão, ponta para a frente e para cima
            l=11.; f=R2@np.array([0,.0,-1.]); cima=R2@np.array([0,-1.,0]); d1=(f+cima*0)*l; 
            ex=(f-cima)/2*l; ey=-(f+cima)/2*l       # u da figura e v da figura
            pe=t2-(ex*.15-ey*.85)*1.0
            o=pe-ey*1.0+ey*0
            for s in(-.35,.35): yield t2-ex*.17-ey*.83+R2@np.array([s,0,0]),ex,ey,(0,96,16,16)
        yield from espada_quads(p['f'],R2,t2)
def foto(ps,yaw,alt,L=480,pitch=8):
    img=np.zeros((L,L,3))+[96,120,140]; zb=np.full((L,L),1e9); V=rot((pitch,0,0))@rot((0,yaw,0))
    qs=[q for q in quads(ps) if np.abs(np.cross(q[1],q[2])).sum()>1e-9 and q[3][1]<96]+list(espada_quads(ps))
    ys=[(q[0]+v)[1] for q in qs if q[3][1]<96 for v in(0,q[1],q[2],q[1]+q[2])]; esc=alt/(max(ys)-min(ys)); m=(max(ys)+min(ys))/2
    for o,a,b,(tu,tv,tw,th) in qs:
        o=V@(o-np.array([0,m,0])); a=V@a; b=V@b; n=np.cross(a,b); n=n/(np.linalg.norm(n)+1e-9); pt=np.array([o,o+a,o+a+b,o+b])[:,:2]*esc+L/2
        x0,y0=np.maximum(np.floor(pt.min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(pt.max(0)).astype(int),L)
        if x1<=x0 or y1<=y0: continue
        yy,xx=np.mgrid[y0:y1,x0:x1]; px=(xx+.5-L/2)/esc-o[0]; py=(yy+.5-L/2)/esc-o[1]; det=a[0]*b[1]-a[1]*b[0]
        if abs(det)<1e-6: continue
        s=(px*b[1]-py*b[0])/det; t=(a[0]*py-a[1]*px)/det; z=o[2]+s*a[2]+t*b[2]; tx=T[tv+np.clip((t*th).astype(int),0,th-1),tu+np.clip((s*tw).astype(int),0,tw-1)]
        ok=(s>=0)&(s<1)&(t>=0)&(t<1)&(tx[...,3]>100)&(z<zb[y0:y1,x0:x1]-1e-6); luz=.85+.5*abs(n@np.array([.35,-.75,-.55]))
        img[y0:y1,x0:x1][ok]=np.clip(tx[...,:3]*luz,0,255)[ok]; zb[y0:y1,x0:x1][ok]=z[ok]
    return img
for nome,ps,alt in(('esq',esq,230),('wit',wit,330),('a',a,400),('b',b,400),('c',c,400)):
    for i,y in enumerate((0,32,205)): f=foto(ps,y,alt); png(f'{sai}/{nome}{i}.png',np.concatenate([f,np.full(f.shape[:2]+(1,),255)],2))
