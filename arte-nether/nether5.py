#!/usr/bin/env python3
"""Seis mutantes do Nether com marca própria, só com texturas do Minecraft. Uso: nether5.py <pasta> <referências> [nomes]"""
import sys,os,numpy as np
from nether2 import *
rng=np.random.default_rng(7)
def bl(tx,x,y,z,w,h,d): return dict(tx=tx,uv=(0,0),t0=(1,1,1),bl=1,p=(x,y,z),t=(w,h,d))
def cb(tx,l,x=0,y=0,z=0): return bl(tx,x-l/2,y-l/2,z-l/2,l,l,l)
def plano(tx,w,h,face=(0,0,16,16)): return dict(tx=tx,uv=(0,0),t0=(1,1,1),face=face,p=(-w/2,-h,0),t=(w,h,0))
def cruz(n,tx,x,y,z,w,h=None,rx=0,rz=0,face=(0,0,16,16)):     # figura em X, como plantas e fogo
    h=h or w; return P('z'+n,(x,y,z),(rx,0,rz),[],[P('z1',(0,0,0),(0,45,0),[plano(tx,w,h,face)]),P('z2',(0,0,0),(0,-45,0),[plano(tx,w,h,face)])])
def corr(n,x,y,z,l,rx=0,rz=0,g=1.): # corrente do jogo
    m=int(np.ceil(l/(16*g))); return P('co'+n,(x,y,z),(rx,0,rz),[],[P('e%d%d'%(i,q),(0,(i+1)*l/m,0),(0,45+90*q,0),[plano('chain',3*g,l/m,(3*q,0,3,16))]) for i in range(m) for q in(0,1)])
def cadeia(n,x,y,z,rx,rz,segs,fim=()):    # peça que curva: cada pedaço nasce na ponta do anterior
    def f(i):
        c,l,ax,az=segs[i]; return [P('%s%d'%(n,i+1),(0,l,0),(ax,0,az),segs[i+1][0] if i+1<len(segs) else [],f(i+1) if i+1<len(segs) else list(fim))]
    return P(n+'0',(x,y,z),(rx,0,rz),segs[0][0],f(0))
def anelp(n,r,f,tomb=0): return [P('an%d'%i,(np.sin(a)*r,-np.cos(a)*r,0),(0,0,np.degrees(a)),f(i)) for i in range(n) for a in[2*np.pi*i/n]]
N={}
def faixa(n,x,y,rz,l,m,g=4.2): return P('fx'+n,(x,y,-12.45),(0,0,rz),[dict(plano('chain',g,l/m,(0,0,3,16)),p=(-g/2,i*l/m,0)) for i in range(m)])   # corrente rente ao corpo
# ---------------------------------------------------------------- GHAST: acorrentado, com bolas de magma nos tentáculos
def te(n,x,z,l,rx,rz,bola): 
    seg=lambda e,k: B('ghast',(0,0),-1,0,-1,2,7,2,(e,k,e)); a=l/3
    return cadeia('t%s'%n,x,11.5,z,rx,rz,[([seg(2,a/7)],a,-rx*.5+8,-rz*.7),([seg(1.7,a/7)],a,10,-rz*.5),([seg(1.4,a/7)],a,0,0)],[P('bo',(0,3,0),(10,20,8),[cb('magma',bola),],[cruz('f','fire_0',0,-bola*.2,0,bola*1.25,bola*1.3)])] if bola else [])
ts=[te(str(i),(i%3-1)*8,(i//3-1)*8,l,(i//3-1)*16,-(i%3-1)*16,b) for i,(l,b) in enumerate(((27,8),(20,0),(30,8),(22,0),(33,9),(20,0),(28,8),(19,0),(25,8)))]
N['ghast']=[P('c',(0,0,0),(0,0,0),[gh('ghast_shooting',1.5)],ts+[
  *[P('k%d'%q,(0,0,0),(0,90*q,0),[],[faixa('r%d'%w,-12.4,10.9,-90,24.8,2,3) for w in(0,)]+([faixa('d1',-12,-11,-52,31,3),faixa('d2',12,-11,52,31,3)] if q else [])) for q in range(4)],
  *[cruz('topo%d'%i,'fire_0',x,-11.6,z,l,h) for i,(x,z,l,h) in enumerate(((0,0,18,25),(-7,-7,11,13),(7,-7,11,15),(-7,7,11,15),(7,7,11,13)))],
  *[P('ar%d'%i,(np.sin(a)*24,-6+3*(i%2),np.cos(a)*24),(10,i*30,12),[cb('magma',4.5)],[cruz('f','fire_0',0,-1,0,6,8)]) for i in range(6) for a in[i*np.pi/3+.5]]])]
# ---------------------------------------------------------------- CUBO DE MAGMA: vulcão andante
def lasca(n,x,z,y,l,e,rx,rz): return P('la'+n,(x,y,z),(rx,0,rz),[bl('basalt_side',-e/2,-l,-e/2,e,l,e)])
mg=magma(3.6,.8,.5,1.5)
N['magma']=[P('c',(0,0,0),(0,0,0),[],mg+[P('cr',(0,-17.6,0),(0,0,0),[bl('blackstone',-13,-5,-13,26,5,7),bl('blackstone',-13,-5,6,26,5,7),bl('blackstone',-13,-5,-6,7,5,12),bl('blackstone',6,-5,-6,7,5,12),bl('magma',-10,-9,-10,20,4,5),bl('magma',-10,-9,5,20,4,5),bl('magma',-10,-9,-5,5,4,10),bl('magma',5,-9,-5,5,4,10),bl('lava_still',-5,-8,-5,10,1,10)],
   [cruz('fg','fire_0',0,-7.5,0,14,22),*[P('es%d'%i,(0,17.6,0),(0,r,0),[bl('lava_still',x,-26.9,-13.8,w,1,9),bl('lava_still',x,-26.9,-13.9,w,10.5,.9),bl('lava_still',x,-16.8,-15.6,w,l,1.2),bl('lava_still',x+w*.3,-17+l,-15.4,w*.45,4,.9)]) for i,(r,x,w,l) in enumerate(((0,-1.7,3.4,9),(0,9.8,3.6,21),(0,-13,3,14),(90,-4,5,23),(90,6,3,13),(-90,-2,5,19),(180,-6,5,24),(180,5,4,12)))],
    *[P('pe%d'%i,(x,y,z),(20*i,35*i,15),[cb('magma',l)],[cruz('f','fire_0',0,0,0,l*1.3,l*1.7)]) for i,(x,y,z,l) in enumerate(((-9,-25,2,4.5),(7,-31,-3,5.5),(12,-20,5,3.5),(-3,-38,3,3.5)))]]),
   lasca('1',-15,-9,15,19,5,18,-30),lasca('2',15,-9,15,17,5,18,30),lasca('3',-16,6,15,24,6,-10,-24),lasca('4',16,7,15,22,6,-12,26),lasca('5',-6,15,15,20,5,-24,-8),lasca('6',7,15,15,24,5,-24,8),
   P('br',(-19,2,-8),(0,20,0),[],magma(1.2,.25,.3,1.5))])]
# ---------------------------------------------------------------- STRIDER: ilha da floresta distorcida nas costas
def fungo(n,x,z,h,l,rz=0,rx=0): return P('fu'+n,(x,-8.4,z),(rx,0,rz),[bl('warped_stem',-1.5,-h,-1.5,3,h,3),bl('warped_wart_block',-l/2,-h-4,-l/2,l,4.5,l),bl('warped_wart_block',-l/2+1.6,-h-7,-l/2+1.6,l-3.2,3,l-3.2),cb('shroomlight',2.6,l/2-.8,-h-.2,-l/2+1),cb('shroomlight',2.2,-l/2+1.4,-h,l/2-1)],
   [P('ci%d'%i,(sx*l*.42,-h+.5,sz*l*.42),(0,45,0),[dict(plano('twisting_vines_plant',4,8),p=(-2,0,0))]) for i,(sx,sz) in enumerate(((-1,-1),(1,1),(-1,1)))])
lt=(1.35,1.75,1.35)
N['strider']=[P('c',(0,-14,0),(-3,0,0),[B('strider',(0,0),-8,-6,-8,16,14,16,1.4),bl('netherrack',-13,-11,-13,26,4,26),bl('warped_nylium',-13.4,-12.4,-13.4,26.8,2,26.8)],cerdas(1.4,1.5,(-3,0,3))+[P('il',(0,-4,0),(0,0,0),[],[fungo('1',4,4,22,15,4,-4),fungo('2',-7.5,-3,12,10,-9,3),fungo('3',8.5,-8,7,7,10,8),cruz('a','warped_fungus',-1,-8.4,-9,8),cruz('b','warped_fungus',-9,-8.4,8,7),cruz('c','warped_roots',2,-8.4,-6,9),cruz('d','nether_sprouts',-3,-8.4,9,9),cruz('e','warped_roots',10,-8.4,2,8)]),
    *[P('pd%d'%i,(x,-8,z),(0,r,0),[dict(plano('twisting_vines_plant',7,l),p=(-3.5,0,0))]) for i,(x,z,r,l) in enumerate(((-13.6,-6,90,12),(13.6,3,90,15),(-13.6,7,90,16),(5,13.6,0,14),(-8,-13.6,0,9)))]]),
  *[P(n,(x,-4,z),(rx,0,rz),[B('strider',uv,-2,0,-2,4,17,4,lt),bl('magma',-3.3,25,-3.3,6.6,4,6.6)]) for n,x,z,uv,rx,rz in(('a',-8,-7,(0,32),-13,10),('b',8,-7,(0,55),-13,-10),('c',-8,7,(0,32),13,10),('d',8,7,(0,55),13,-10))]]
# ---------------------------------------------------------------- HOGLIN: mamute de presas curvas, crista de basalto e juba de fogo
def presa(n,sx,s,uv=(10,13),t='hoglin',corte=9):
    seg=lambda e,k: [B(t,uv,-1,-11,-1,2,11,2,(e,k,e))]
    L=[(2.7,.95,22,20),(2.4,.9,-34,-26),(2.0,.85,-36,-26),(1.5,.7,-30,-18)][:corte]
    def f(i):
        e,k,_,_=L[i]; 
        if i+1<len(L): return [P('%s%d'%(n,i+1),(0,-10*k,0),(L[i+1][2],0,L[i+1][3]*sx),seg(L[i+1][0]*s,L[i+1][1]*s),f(i+1))]
        return []
    return P(n,(sx*8.5*s,1*s,-15*s),(70,0,sx*38),seg(L[0][0]*s,L[0][1]*s),f(0))
def orel(t,s): return [P('od',(-6*s,-2*s,-3*s),(0,0,-40),[B(t,(1,1),-6,-1,-2,6,1,4,s)]),P('oe',(6*s,-2*s,-3*s),(0,0,40),[B(t,(1,6),0,-1,-2,6,1,4,s)])]
def crista(tx,fogo,ks): return [q for i,(z,h,e) in enumerate(ks) for q in (P('q%d'%i,(0,-9,z),(-24,0,0),[bl(tx,-e/2,-h,-e/2,e,h,e)]),P('qa%d'%i,(-6,-8,z+2),(-22,0,-32),[bl(tx,-e*.4,-h*.7,-e*.4,e*.8,h*.7,e*.8)]),P('qb%d'%i,(6,-8,z+2),(-22,0,32),[bl(tx,-e*.4,-h*.7,-e*.4,e*.8,h*.7,e*.8)]),cruz('fo%d'%i,fogo,0,-9.2,z+3,15,h*1.55,-16))]
N['hoglin']=[P('c',(0,-1,2),(-9,0,0),[B('hoglin',(1,1),-8,-7,-13,16,14,26,(1.4,1.4,1.15))],crista('basalt_side','fire_0',((-11,17,5),(-3,14,4.5),(5,10,4),(12,7,3.5)))),
  P('cabeca',(0,-5,-14),(0,0,0),[],[P('cb',(0,0,0),(42,0,0),[B('hoglin',(61,1),-7,-3,-19,14,6,19,1.35)],orel('hoglin',1.35)+[presa('p',-1,1.15),presa('q',1,1.15,(1,13)),P('t1',(-5,-3,-23),(-30,0,-8),[B('hoglin',(10,13),-1,-11,-1,2,11,2,(1.3,.6,1.3))]),P('t2',(5,-3,-23),(-30,0,8),[B('hoglin',(1,13),-1,-11,-1,2,11,2,(1.3,.6,1.3))])])])]+hp2('hoglin')
for q in N['hoglin'][2:]: q['c'].append(bl('magma',-4.8,16 if q['n'][0]=='f' else 11.6,-4.8,9.6,3.2,9.6))
# ---------------------------------------------------------------- ZOGLIN: carcaça aberta, costelas para fora e fogo das almas
def costelas():
    r=[]
    for i,z in enumerate((-9,-3,3,9)):
        for sx in(-1,1): r.append(P('k%d%d'%(i,sx),(sx*8,-10,z),(0,0,sx*62),[bl('bone_block_side',-1.3,-11,-1.3,2.6,11,2.6)],[P('k2',(0,-10,0),(0,0,sx*52),[bl('bone_block_side',-1.1,-10,-1.1,2.2,10,2.2)],[P('k3',(0,-9,0),(0,0,sx*48),[bl('bone_block_side',-.9,-8,-.9,1.8,8,1.8)])])]))
    return r
N['zoglin']=[P('c',(0,-1,2),(-9,0,0),[B('zoglin',(1,1),-8,-7,-13,16,14,26,(1.4,1.4,1.15))],costelas()+[x for i,(z,h) in enumerate(((-12,9),(-6,10),(0,9),(6,8),(12,6))) for x in(P('vt%d'%i,(0,-9,z),(-20,0,0),[bl('bone_block_side',-2,-h,-2,4,h,4)]),cruz('af%d'%i,'soul_fire_0',0,-9.4,z+3,15,h*1.9,-10))]),
  P('cabeca',(0,-5,-14),(0,0,-9),[],[P('cb',(0,0,0),(42,0,0),[B('zoglin',(61,1),-7,-3,-19,14,6,19,1.35)],orel('zoglin',1.35)+[presa('p',-1,1.1,(10,13),'zoglin'),presa('q',1,1.1,(1,13),'zoglin',2),P('ol',(-7.2,-4.6,-9),(-42,0,0),[],[cruz('o','soul_fire_0',0,1,0,6,10)])])]),
  corr('1',9,-2,-13,26,20,-8,1.6),corr('2',-9,-2,-10,22,10,8,1.6)]+hp2('zoglin')
# ---------------------------------------------------------------- BLAZE: sol de varas e punhos flutuantes
def punho(n,sx): return P('pu'+n,(sx*24,9,-7),(-30,0,sx*-14),[cb('magma',8)],[P('v%d'%i,(x*3.6,0,z*3.6),(0,0,0),[vara((1.7,1.5,1.7))]) for i,(x,z) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1)))]+[P('dd',(0,7,0),(0,0,0),[bl('nether_bricks',-5,-1,-5,10,3,10)]),cruz('f','fire_0',0,-4,0,13,14)])
N['blaze']=[P('c',(0,0,0),(0,0,0),[B('blaze',(0,0),-4,-4,-4,8,8,8,1.7)],[
  P('sol',(0,-3,9),(0,0,0),[],anelp(16,19,lambda i:[B('blaze',(0,16),-1,-4,-1,2,8,2,(1.5,1.9 if i%2==0 else 1.2,1.5))])+anelp(16,11.5,lambda i:[bl('nether_bricks',-2.4,-1.5,-1.2,4.8,3,2.4)])+anelp(8,24,lambda i:[],0)+[P('fs%d'%i,(np.sin(a)*24,-np.cos(a)*24,0),(0,0,np.degrees(a)),[plano('fire_0',9,11)]) for i in range(8) for a in[i*np.pi/4]]),
  P('elmo',(0,-6.8,0),(0,0,0),[bl('nether_bricks',-7.4,-1,-7.4,14.8,3,14.8),bl('nether_bricks',-1.6,-6,-8,3.2,8,2)],[cruz('cr','fire_0',0,-1,0,15,15)]),
  P('tr',(0,9,0),(0,0,0),[cb('magma',8,0,2,0),cb('magma',6,0,10,0),cb('magma',4,0,16.5,0)],[cruz('ft','fire_0',0,24,0,17,26)]),
  P('a2',(0,18,0),(8,0,-8),[],anel(8,11,0,(1.2,1.3,1.2),f=.3,dy=2)),punho('d',-1),punho('e',1)])]
if __name__=='__main__':
    sai,ref=sys.argv[1:3]; os.makedirs(sai,exist_ok=True); carrega(ref); so=sys.argv[3:]
    for k in N:
        if so and k not in so: continue
        e=min(foto(N[k],y,430,larg=450)[1] for y in(0,35,205)); f=np.concatenate([foto(O[k],35,esc=e)[0]]+[foto(N[k],y,esc=e)[0] for y in(0,35,205)],1); png(f'{sai}/{k}.png',np.concatenate([f,np.full(f.shape[:2]+(1,),255)],2)); print(k)
