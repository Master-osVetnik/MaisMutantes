#!/usr/bin/env python3
"""Mutantes do Nether feitos com as peças e texturas do Minecraft (lidas do jogo, nunca copiadas para o mod).
Uso: nether2.py <pasta> <pasta com .rgba e tam.txt>"""
import sys,os,copy,numpy as np
from gerar import png,ret,rot
from modelos import P
TX={}
BRILHA=('fire_0','soul_fire_0','lava_still','magma','shroomlight')
def carrega(ref):
    for l in open(f'{ref}/tam.txt'):
        n,w,h=l.split(); n=n[:-4]; TX[n]=np.fromfile(f'{ref}/{n}.rgba',np.uint8).reshape(int(h),int(w),4).astype(float)
def B(tx,uv,x,y,z,w,h,d,s=1,esp=False):
    """caixa do modelo original (posição e tamanho dele), aumentada s vezes (número ou x,y,z)"""
    s=(s,)*3 if not isinstance(s,tuple) else s
    return dict(tx=tx,uv=uv,t0=(w,h,d),p=(x*s[0],y*s[1],z*s[2]),t=(w*s[0],h*s[1],d*s[2]),esp=esp)
def item(nome,l=16,cabo=(3,12)):      # figura do item com espessura, cabo na origem, ponta para a frente e para cima
    e=l/16; c=[]
    for y in range(16):
        for x in range(16): 
            c.append(dict(tx=nome,uv=(x,y),px=1,p=(-e/2,(y-cabo[1])*e,-(x-cabo[0]+1)*e),t=(e,e,e)))
    return c
def quads(ps,Rm=np.eye(3),t=np.zeros(3)):
    for p in ps:
        t2=t+Rm@np.array(p['p'],float); R2=Rm@rot(p['r']); g=lambda q: R2@np.array(q,float)
        for k in p['c']:
            if k.get('px') and TX[k['tx']][k['uv'][1],k['uv'][0],3]<100: continue
            (x,y,z),(w,h,d)=k['p'],k['t']; u,v=k['uv']; X,Y,Z=x+w,y+h,z+d
            for f,o,a,b in[('frente',(x,y,z),(w,0,0),(0,h,0)),('tras',(X,y,Z),(-w,0,0),(0,h,0)),('dir',(x,y,Z),(0,0,-d),(0,h,0)),('esq',(X,y,z),(0,0,d),(0,h,0)),('cima',(x,y,Z),(w,0,0),(0,0,-d)),('baixo',(x,Y,Z),(w,0,0),(0,0,-d))]:
                r=(0,0,max(1,min(16,round(np.linalg.norm(a)))),max(1,min(16,round(np.linalg.norm(b))))) if k.get('bl') else k['face'] if 'face' in k else (u,v,1,1) if k.get('px') else ret(f,u,v,*k['t0'])
                if k.get('esp') and not k.get('px'):      # peça espelhada, como o Minecraft faz
                    f2={'dir':'esq','esq':'dir'}.get(f,f); r=ret(f2,u,v,*k['t0']); r=(r[0]+r[2],r[1],-r[2],r[3])
                if r[2] and r[3]: yield t2+g(o),g(a),g(b),r,TX[k['tx']]
        yield from quads(p['f'],R2,t2)
def foto(ps,yaw,alt=None,L=480,pitch=8,esc=None,larg=430):
    V=rot((pitch,0,0))@rot((0,yaw,0)); qs=[(V@o,V@a,V@b,r,T) for o,a,b,r,T in quads(ps)]
    pts=np.array([o+v for o,a,b,_,_ in qs for v in(0*a,a,b,a+b)]); mn,mx=pts.min(0),pts.max(0); c=(mn+mx)/2
    if esc is None: esc=min(alt/(mx[1]-mn[1]),larg/(mx[0]-mn[0]))
    img=np.zeros((L,L,3))+[96,120,140]; zb=np.full((L,L),1e9)
    for o,a,b,(tu,tv,tw,th),T in qs:
        o=o-np.array([c[0],c[1],0]); n=np.cross(a,b); n=n/(np.linalg.norm(n)+1e-9); pt=np.array([o,o+a,o+a+b,o+b])[:,:2]*esc+L/2
        x0,y0=np.maximum(np.floor(pt.min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(pt.max(0)).astype(int),L); det=a[0]*b[1]-a[1]*b[0]
        if x1<=x0 or y1<=y0 or abs(det)<1e-9: continue
        yy,xx=np.mgrid[y0:y1,x0:x1]; px=(xx+.5-L/2)/esc-o[0]; py=(yy+.5-L/2)/esc-o[1]
        s=(px*b[1]-py*b[0])/det; t=(a[0]*py-a[1]*px)/det; z=o[2]+s*a[2]+t*b[2]
        ix=np.floor(tu+np.clip(s,0,.9999)*tw+(-1e-6 if tw<0 else 0)).astype(int); tx=T[np.clip(np.floor(tv+np.clip(t,0,.9999)*th).astype(int),0,T.shape[0]-1),np.clip(ix,0,T.shape[1]-1)]
        ok=(s>=0)&(s<1)&(t>=0)&(t<1)&(tx[...,3]>100)&(z<zb[y0:y1,x0:x1]-1e-6); luz=1.12 if any(T is TX.get(q) for q in BRILHA) else .72+.42*abs(n@np.array([.35,-.75,-.55]))
        img[y0:y1,x0:x1][ok]=np.clip(tx[...,:3]*luz,0,255)[ok]; zb[y0:y1,x0:x1][ok]=z[ok]
    return img,esc
O={}; M={}
# ---------------------------------------------------------------- ghast
def gh(tx,s): return B(tx,(0,0),-8,-8,-8,16,16,16,s)
def tent(n,x,z,l,s,rx=0,rz=0): return P('t%s'%n,(x,0,z),(rx,0,rz),[B('ghast',(0,0),-1,0,-1,2,min(l,13),2,s)])
def tents(s,ls,k=1,y=0): return [dict(tent(i,((i%3-(i//3%2)*.5+.25)/2*2-1+.25)*5*k,(i//3/2*2-1)*5*k,l,s),p=(((i%3-(i//3%2)*.5+.25)-.75)*5*k,y,(i//3-1)*5*k)) for i,l in enumerate(ls)]
O['ghast']=[P('c',(0,0,0),(0,0,0),[gh('ghast',1)],tents(1,[9,12,8,11,13,10,9,12,8],1,7))]
M['ghast']=[P('c',(0,0,0),(0,0,0),[gh('ghast_shooting',1.5)],tents((1.8,2.2,1.8),[11,13,9,12,13,11,10,13,9],1.55,11)+
  [P('d',(-15,3,2),(0,38,-8),[gh('ghast',.95)],tents((1,1.5,1),[9,12,8,11,13,10,9,12,8],.95,6)),P('e',(15,3,2),(0,-38,8),[gh('ghast',.95)],tents((1,1.5,1),[12,9,11,8,13,10,12,8,9],.95,6))])]
# ---------------------------------------------------------------- cubo de magma
UV=[(0,0),(0,1),(24,10),(24,19),(0,4),(0,5),(0,6),(0,7)]
def magma(s,vao=0,torto=0,nuc=1):
    c=[P('n',(0,0,0),(0,0,0),[B('magmacube',(0,16),-2,-2,-2,4,4,4,s*nuc)])]
    for i,uv in enumerate(UV):
        k=((i*5)%4-1.5)*torto; c.append(P('f%d'%i,(k,(i-4)*(s+vao),-k*.6),(0,k*5,0),[B('magmacube',uv,-4,0,-4,8,1,8,s)]))
    return c
O['magma']=[P('c',(0,0,0),(0,0,0),[],magma(2))]
M['magma']=[P('c',(0,0,0),(0,0,0),[],magma(3.4,1.1,1,1.5)+[P('b1',(9,-21,-3),(0,-20,12),[],magma(1.1,.25,.3,1.5)),P('b2',(-17,8,-8),(0,25,-10),[],magma(.9,.2,.3,1.5)),P('b3',(16,-3,9),(8,30,14),[],magma(1,.2,.3,1.5))])]
# ---------------------------------------------------------------- strider
def cerdas(l,s=1,ys=(-5,-1,3)):
    r=[]
    for i,(uv,y,a) in enumerate(((((16,33)),ys[0],-1),((16,49),ys[1],-1),((16,65),ys[2],-1))):
        r+=[P('cd%d'%i,(-8*l,y*l,-8*l),(0,0,-50-10*i+30),[B('strider',uv,-12,0,0,12,0,16,s)]),P('ce%d'%i,(8*l,y*l,-8*l),(0,0,50+10*i-30),[B('strider',uv,0,0,0,12,0,16,s,True)])]
    return r
def sper(n,x,y,z,uv,s,rx=0,rz=0): return P(n,(x,y,z),(rx,0,rz),[B('strider',uv,-2,0,-2,4,17,4,s)])
O['strider']=[P('c',(0,1,0),(0,0,0),[B('strider',(0,0),-8,-6,-8,16,14,16)],cerdas(1)),sper('a',-4,8,0,(0,32),1),sper('b',4,8,0,(0,55),1)]
M['strider']=[P('c',(0,-12,0),(-4,0,0),[B('strider',(0,0),-8,-6,-8,16,14,16,1.4)],cerdas(1.4,1.5)+[P('topo',(0,-9,0),(0,0,0),[],[P('m%d'%i,(-3+i*3,0,-9),(0,0,-90+(i-1)*24),[B('strider',(16,33),0,0,0,12,0,16,(.7,1,1.2))]) for i in range(3)])]),
  sper('a',-8,-2,-7,(0,32),(1.25,1.65,1.25),-14,9),sper('b',8,-2,-7,(0,55),(1.25,1.65,1.25),-14,-9),sper('c',-8,-2,7,(0,32),(1.25,1.65,1.25),14,9),sper('d',8,-2,7,(0,55),(1.25,1.65,1.25),14,-9)]
# ---------------------------------------------------------------- piglins
def pcab(t,s=1,rot_=(0,0,0),p=(0,0,0),presa=1): return P('cabeca',p,rot_,[B(t,(0,0),-5,-8,-4,10,8,8,s),B(t,(31,1),-2,-4,-5,4,4,1,s),dict(B(t,(2,4),2,-2,-5,1,2,1,s),t=(s,2*s*presa,s),p=(2*s,-2*s*presa,-5*s)),dict(B(t,(2,0),-3,-2,-5,1,2,1,s),t=(s,2*s*presa,s),p=(-3*s,-2*s*presa,-5*s))],
   [P('oe',(4.5*s,-6*s,0),(0,0,-30),[B(t,(51,6),0,0,-2,1,5,4,s)]),P('od',(-4.5*s,-6*s,0),(0,0,30),[B(t,(39,6),-1,0,-2,1,5,4,s)])])
def camada(t,uv,uv2,x,y,z,w,h,d,s=1):
    s=(s,)*3 if not isinstance(s,tuple) else s; b=B(t,uv2,x,y,z,w,h,d,s); g=.35*max(s); b['p']=tuple(q-g for q in b['p']); b['t']=tuple(q+2*g for q in b['t']); return [B(t,uv,x,y,z,w,h,d,s),b]
def ptro(t,s=1): return camada(t,(16,16),(16,32),-4,0,-2,8,12,4,s)
def pbra(t,lado,s=1): return camada(t,(40,16),(40,32),-3,-2,-2,4,12,4,s) if lado<0 else camada(t,(32,48),(48,48),-1,-2,-2,4,12,4,s)
def pper(t,lado,s=1): return camada(t,(0,16) if lado<0 else (16,48),(0,32) if lado<0 else (0,48),-2,0,-2,4,12,4,s)
def mao(l,it,rx,tam=16,x=0,cabo=(3,12)): return P('mao',(x,l,0),(rx,0,0),item(it,tam,cabo))
def pig(t,it,tam=16,rx=(-25,-10)): return [P('c',(0,0,0),(0,0,0),ptro(t),[pcab(t),P('bd',(-5,2,0),(rx[0],0,0),pbra(t,-1),[mao(9,it,0,tam,-1)]),P('be',(5,2,0),(rx[1],0,0),pbra(t,1))]),P('pd',(-1.9,12,0),(0,0,0),pper(t,-1)),P('pe',(1.9,12,0),(0,0,0),pper(t,1))]
O['piglin']=pig('piglin','golden_sword'); O['barbaro']=pig('piglin_brute','golden_axe'); O['zumbi']=pig('zombified_piglin','golden_sword',16,(-70,-70))
def pernas(t,s,x,y,ab=3): return [P('pd',(-x,y,0),(0,0,ab),pper(t,-1,s)),P('pe',(x,y,0),(0,0,-ab),pper(t,1,s))]
p='piglin'; M['piglin']=[P('c',(0,-9,0),(4,0,0),ptro(p,(1.7,1.4,1.6)),[pcab(p,1.25,(-4,0,0),(0,0,-1),1.8),
   P('b1',(-8,2,0),(-50,0,26),pbra(p,-1,1.25),[dict(mao(11,'golden_sword',0,20,-1),r=(0,0,-52))]),P('b2',(8,2,0),(-50,0,-26),pbra(p,1,1.25),[dict(mao(11,'golden_sword',0,20,1),r=(0,0,52))]),
   P('b3',(-7,9,0),(-28,0,30),pbra(p,-1,1.05),[mao(9,'crossbow_standby',-20,15,-1,(8,8))]),P('b4',(7,9,0),(-28,0,-30),pbra(p,1,1.05),[mao(9,'crossbow_standby',-20,15,1,(8,8))])])]+pernas(p,(1.4,1.35,1.4),3.6,7.8)
p='piglin_brute'; M['barbaro']=[P('c',(0,-9,1),(13,0,0),ptro(p,(2.7,1.5,2.6)),[pcab(p,1.35,(-10,0,0),(0,1,-5),2.4),
   P('b1',(-13,3,0),(-34,0,14),pbra(p,-1,(2,1.75,2)),[mao(16,'golden_axe',4,30,-2)]),P('b2',(13,3,0),(-34,0,-14),pbra(p,1,(2,1.75,2)),[mao(16,'golden_axe',4,30,2)])])]+pernas(p,(1.9,1.35,1.9),6,8,4)
p='zombified_piglin'; M['zumbi']=[P('c',(0,-4,1),(26,0,6),ptro(p,(1.8,1.3,1.7)),[pcab(p,1.35,(-18,0,-16),(1,0,-4),1.6),
   P('b1',(-9,3,0),(-60,0,10),pbra(p,-1,(1.9,1.8,1.9)),[mao(17,'golden_sword',25,26,-2)]),P('b2',(8,2,0),(-85,0,-12),pbra(p,1,(.95,1.25,.95)))])]+[P('pd',(-3.6,10,2),(-12,0,3),pper(p,-1,(1.4,1.2,1.4))),P('pe',(3.6,10,2),(14,0,-3),pper(p,1,(1.4,1.2,1.4)))]
# ---------------------------------------------------------------- hoglin e zoglin
def hcab(t,s=1,ch=1,r=50,p=(0,2,-12),extra=False,ry=0,rz=0,quebra=False):
    c=[P('od',(-6*s,-2*s,-3*s),(0,0,-40),[B(t,(1,1),-6,-1,-2,6,1,4,s)]),P('oe',(6*s,-2*s,-3*s),(0,0,40),[B(t,(1,6),0,-1,-2,6,1,4,s)]),
       P('cd',(-7*s,2*s,-12*s),(0,0,0),[B(t,(10,13),-1,-11,-1,2,11,2,(s,s*ch,s))]),P('ce',(7*s,2*s,-12*s),(0,0,0),[B(t,(1,13),-1,-11,-1,2,11,2,(s,s*ch*(.45 if quebra else 1),s))])]
    if extra: c+=[P('cd2',(-7.4*s,2*s,-6*s),(16,0,-24),[B(t,(10,13),-1,-11,-1,2,11,2,(s,s*ch*.8,s))]),P('ce2',(7.4*s,2*s,-6*s),(16,0,24),[B(t,(1,13),-1,-11,-1,2,11,2,(s,s*ch*.8,s))])]
    return P('cabeca',p,(0,ry,rz),[],[P('cb',(0,0,0),(r,0,0),[B(t,(61,1),-7,-3,-19,14,6,19,s)],c)])
def hper(t,k=1,sf=1,st=1): return [P('fd',(-4*k,10,-8.5*k),(0,0,0),[B(t,(66,42),-3,0,-3,6,14,6,sf)]),P('fe',(4*k,10,-8.5*k),(0,0,0),[B(t,(41,42),-3,0,-3,6,14,6,sf)]),P('td',(-5*k,13,10*k),(0,0,0),[B(t,(21,45),-2.5,0,-2.5,5,11,5,st)]),P('te',(5*k,13,10*k),(0,0,0),[B(t,(0,45),-2.5,0,-2.5,5,11,5,st)])]
def hog(t): return [P('c',(0,7,0),(0,0,0),[B(t,(1,1),-8,-7,-13,16,14,26)],[P('j',(0,-14,-5),(0,0,0),[B(t,(90,33),0,0,-9,0,10,19)])]),hcab(t)]+hper(t)
O['hoglin']=hog('hoglin'); O['zoglin']=hog('zoglin')
def hcorpo(t): return P('c',(0,-1,2),(-9,0,0),[B(t,(1,1),-8,-7,-13,16,14,26,(1.4,1.4,1.15))],[P('j%d'%i,(x,-22,-8),(0,0,rz),[B(t,(90,33),0,0,-9,0,10,19,1.35)]) for i,(x,rz) in enumerate(((0,0),(-3,-22),(3,22)))])
def hp2(t): q=hper(t,1.5,(1.5,1.35,1.5),(1.4,1.3,1.4)); [x.__setitem__('p',(x['p'][0],5 if x['n'][0]=='f' else 9.7,x['p'][2])) for x in q]; return q
M['hoglin']=[hcorpo('hoglin'),hcab('hoglin',1.3,1.55,46,(0,-6,-14),True)]+hp2('hoglin')
M['zoglin']=[hcorpo('zoglin'),hcab('zoglin',1.0,1.45,46,(-8,-6,-14),False,16,-6),hcab('zoglin',1.0,1.45,52,(8,-5,-13),False,-16,6,True)]+hp2('zoglin')
# ---------------------------------------------------------------- blaze
def vara(s=1): return B('blaze',(0,16),-1,-4,-1,2,8,2,s)
def anel(n,r,y,s,rz=0,rx=0,f=0,dy=0): return [P('v%d'%i,(np.cos(a)*r,y+(i%2)*dy,np.sin(a)*r),(0,0,0),[],[P('w',(0,0,0),(0,90-np.degrees(a),0),[],[P('u',(0,0,0),(rx,0,rz),[vara(s)])])]) for i in range(n) for a in[2*np.pi*i/n+f]]
O['blaze']=[P('c',(0,0,0),(0,0,0),[B('blaze',(0,0),-4,-4,-4,8,8,8)],anel(4,9,0,1,dy=2)+anel(4,7,6,1,f=.8,dy=2)+anel(4,5,13,1,f=.5,dy=2))]
M['blaze']=[P('c',(0,0,0),(0,0,0),[B('blaze',(0,0),-4,-4,-4,8,8,8,1.7)],[P('a1',(0,2,0),(14,0,12),[],anel(10,16,0,(1.3,1.5,1.3),dy=2)),P('a2',(0,14,0),(-12,0,-12),[],anel(8,12,0,(1.3,1.4,1.3),f=.3,dy=2)),P('esp',(0,0,0),(0,0,0),[],anel(4,3.2,14,(1.5,1.9,1.5),f=.8)+[P('fim',(0,25,0),(0,0,0),[vara((1.7,1.6,1.7))])]),
   P('coroa',(0,-7,0),(0,0,0),[],[P('k%d'%i,(x,-3+abs(x)*.35,0),(0,0,x*5),[vara((.9,1,.9))]) for i,x in enumerate((-5,0,5))])])]
NOMES=[('ghast','Ghast',1.),('magma','Cubo de Magma',1),('strider','Strider',1),('piglin','Piglin',1),('barbaro','Piglin Bárbaro',1),('zumbi','Piglin Zumbi',1),('hoglin','Hoglin',1),('zoglin','Zoglin',1),('blaze','Blaze',1)]
if __name__=='__main__':
    sai,ref=sys.argv[1:3]; os.makedirs(sai,exist_ok=True); carrega(ref); so=sys.argv[3:]
    for k,_,_ in NOMES:
        if so and k not in so: continue
        es=[foto(M[k],y,410)[1] for y in(0,35,205)]; e=min(es); fs=[foto(O[k],35,esc=min(e*1.0,16))[0]]+[foto(M[k],y,esc=e)[0] for y in(0,35,205)]
        f=np.concatenate(fs,1); png(f'{sai}/{k}.png',np.concatenate([f,np.full(f.shape[:2]+(1,),255)],2)); print(k)
