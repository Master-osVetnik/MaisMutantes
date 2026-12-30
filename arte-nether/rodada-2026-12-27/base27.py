"""Desenhista da rodada de 27/12/2026. Peças em pixels do Minecraft (1 unidade = 1 pixel da textura): nada é esticado;
quando a peça é maior que a original, a pele é refeita com os pixels do jogo. As texturas são lidas do client.jar, nunca copiadas para cá."""
import sys,os,io,zipfile,numpy as np
sys.dont_write_bytecode=True
AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(AQUI,'..'),os.path.join(AQUI,'..','..','arte')]
from PIL import Image,ImageDraw,ImageFont
import nether2 as N2
from nether2 import B,P,TX,rot,ret,pcab,ptro,pbra,pper,O
JAR=os.environ.get('MC_JAR',os.path.expanduser('~/.gradle/caches/forge_gradle/minecraft_repo/versions/1.20.1/client.jar'))
_z=zipfile.ZipFile(JAR); _t='assets/minecraft/textures/'
for _n in 'entity/ghast/ghast entity/ghast/ghast_shooting entity/slime/magmacube entity/strider/strider entity/piglin/piglin entity/piglin/piglin_brute entity/piglin/zombified_piglin entity/hoglin/hoglin entity/hoglin/zoglin entity/blaze entity/skeleton/skeleton item/golden_sword item/golden_axe item/crossbow_standby item/crossbow_arrow item/ghast_tear block/fire_0 block/soul_fire_0 block/lava_still block/magma block/shroomlight block/basalt_side block/blackstone block/chain block/warped_stem block/warped_wart_block block/netherrack block/warped_nylium block/twisting_vines_plant block/warped_fungus block/warped_roots block/nether_sprouts block/bone_block_side block/nether_bricks block/gold_block block/gilded_blackstone models/armor/gold_layer_1 models/armor/gold_layer_2 models/armor/netherite_layer_1'.split():
    TX[_n.split('/')[-1]]=np.array(Image.open(io.BytesIO(_z.read(_t+_n+'.png'))).convert('RGBA')).astype(float)
def cor(s,a=255): return np.array([int(s[i:i+2],16) for i in(1,3,5)]+[a],float)
def reg(t,x,y,w,h): return TX[t][y:y+h,x:x+w].copy()
# ------------------------------------------------ peles
def mist(r,sem=0,by=2,bx=3,escuro=.0,ordem=True):
    """refaz a pele no tamanho pedido com manchinhas tiradas da região r; ordem=True respeita o que fica em cima e embaixo"""
    def f(face,w,h):
        g=np.random.default_rng([sem,w,h,sum(map(ord,face))]); H,W=r.shape[:2]; a=np.zeros((h,w,4))
        for y in range(0,h,by):
            for x in range(0,w,bx):
                sy=int((y+g.integers(0,2))/max(h,1)*H) if ordem else g.integers(0,H); sx=g.integers(0,W)
                for j in range(min(by,h-y)):
                    for i in range(min(bx,w-x)): a[y+j,x+i]=r[min(sy+(j if h>H else j),H-1),(sx+i)%W]
        if escuro: a[...,:3]*=(1-escuro*np.linspace(0,1,h)**1.5)[:,None,None]
        return a
    return f
def nove(r,b=1):   # placa: bordas do original, miolo espelhado
    def f(face,w,h):
        H,W=r.shape[:2]; ix=lambda n,N:[i if i<b else N-(n-i) if i>=n-b else b+(lambda k,m:(k%(2*m)) if k%(2*m)<m else 2*m-1-k%(2*m))(i-b,N-2*b) for i in range(n)]
        return r[np.ix_(ix(h,H),ix(w,W))].copy()
    return f
def liso(*cs,sem=1):
    c=[cor(x) for x in cs]
    def f(face,w,h):
        g=np.random.default_rng([sem,w,h,len(face)]); return np.array([[c[g.integers(0,len(c))] for _ in range(w)] for _ in range(h)])
    return f
def grad(r,sem=0):    # degradê vertical do original esticado só na contagem de linhas; cada pixel continua do mesmo tamanho
    def f(face,w,h):
        g=np.random.default_rng([sem,w,h,len(face)]); H,W=r.shape[:2]; a=np.zeros((h,w,4))
        for x in range(w):
            sx=g.integers(0,W); d=g.integers(-1,2)*.5
            for y in range(h): a[y,x]=r[int(np.clip((y+.5)/h*H+d*(H/h if h>H else 1),0,H-1)),sx]
        if face=='cima': a[:]=f2(r[0:2],w,h,g)
        if face=='baixo': a[:]=f2(r[-2:],w,h,g)
        return a
    def f2(q,w,h,g): return np.array([[q[g.integers(0,q.shape[0]),g.integers(0,q.shape[1])] for _ in range(w)] for _ in range(h)])
    return f
def pinta(a,*ops):   # ops: (x,y,w,h,cor)
    a=a.copy()
    for x,y,w,h,c in ops: a[y:y+h,x:x+w]=cor(c)
    return a
def inteira(a):   # depois de rasgar, fica só o pedaço maior: nenhum pixel solto no ar
    h,w=a.shape[:2]; falta={(y,x) for y in range(h) for x in range(w) if a[y,x,3]>0}; maior=set()
    while falta:
        pilha=[falta.pop()]; g=set(pilha)
        while pilha:
            y,x=pilha.pop()
            for q in((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
                if q in falta: falta.remove(q); g.add(q); pilha.append(q)
        if len(g)>len(maior): maior=g
    for y in range(h):
        for x in range(w):
            if (y,x) not in maior: a[y,x,3]=0
    return a
def rasga(a,lado,lo,hi,sem=0,borda='#a86a1a'):
    """arranca uma borda irregular da placa, entre lo e hi pixels, com a beirada escura"""
    a=np.rot90(a,{'cima':0,'dir':1,'baixo':2,'esq':3}[lado]).copy(); g=np.random.default_rng(sem); h,w=a.shape[:2]; v=g.integers(lo,hi+1)
    for x in range(w):
        if x%2==0 or g.random()<.35: v=int(np.clip(v+g.integers(-2,3),lo,hi))
        a[:min(v,h),x,3]=0
        if v<h and a[v,x,3]>0 and v>0: a[v,x,:3]=cor(borda)[:3]
    return inteira(np.rot90(a,{'cima':0,'dir':3,'baixo':2,'esq':1}[lado]).copy())
def furo(a,x,y,linhas,borda='#a86a1a'):   # linhas: deslocamento e largura de cada linha do buraco
    a=a.copy(); h,w=a.shape[:2]; m=np.zeros((h,w),bool)
    for j,(dx,l) in enumerate(linhas): 
        if 0<=y+j<h: m[y+j,max(x+dx,0):max(x+dx+l,0)]=1
    b=np.zeros_like(m); b[1:]|=m[:-1]; b[:-1]|=m[1:]; b[:,1:]|=m[:,:-1]; b[:,:-1]|=m[:,1:]
    a[b&~m&(a[...,3]>0),:3]=cor(borda)[:3]; a[m,3]=0; return a
# ------------------------------------------------ peças
FC=('frente','tras','dir','esq','cima','baixo')
def dimf(f,w,h,d): w,h,d=(max(1,round(q)) for q in(w,h,d)); return {'frente':(w,h),'tras':(w,h),'dir':(d,h),'esq':(d,h),'cima':(w,d),'baixo':(w,d)}[f]
def K(mat,w,h,d,x=0,y=0,z=0,luz=False,so=None,inf=0,**fx):
    """caixa: x e z do centro, y do topo. fx: face=função(pele)->pele, ou uma pele pronta"""
    fs={}
    for f in FC:
        if so and f not in so: continue
        a,b=dimf(f,w,h,d); q=mat(f,a,b)
        if f in fx: q=fx[f](q) if callable(fx[f]) else fx[f]
        fs[f]=q
    return dict(p=(x-w/2-inf,y-inf,z-d/2-inf),t=(w+2*inf,h+2*inf,d+2*inf),fs=fs,luz=luz)
def V(ps,p=(0,24,0),s=1,r=(0,0,0)): q=P('raiz',p,r,[],ps); q['s']=s; return [q]
def figura(a,cabo,luz=False,esp=1):   # item com espessura; cabo na origem, ponta para a frente e para cima
    h,w=a.shape[:2]; c=[]
    for y in range(h):
        for x in range(w):
            if a[y,x,3]>100: c.append(dict(p=(-esp/2,y-cabo[1],-(x-cabo[0]+1)),t=(esp,1,1),fs={f:a[y:y+1,x:x+1] for f in FC},luz=luz))
    return c
def espada(n=16,gasta=()):
    r=TX['golden_sword']; a=np.zeros((n,n,4)); e=n-16
    for y in range(n):
        for x in range(n):
            k=x+(n-1-y); X,Y=x,y-e
            if k>16: m=min((k-16+1)//2,e); X-=m; Y+=m
            if 0<=X<16 and 0<=Y<16: a[y,x]=r[Y,X]
    for x,y in gasta: a[y,x,3]=0
    return a
def quads(ps,Rm=np.eye(3),t=np.zeros(3)):
    for p in ps:
        t2=t+Rm@np.array(p['p'],float); R2=Rm@(p['r'] if isinstance(p['r'],np.ndarray) else rot(p['r']))*p.get('s',1); g=lambda q:R2@np.array(q,float)
        ve=[k for k in p['c'] if 'fs' not in k]
        if ve:
            for o,a,b,r,T in N2.quads([dict(n='',p=(0,0,0),r=(0,0,0),c=ve,f=[])]): yield t2+g(o),g(a),g(b),r,T,any(T is TX.get(q) for q in N2.BRILHA)
        for k in p['c']:
            if 'fs' not in k: continue
            (x,y,z),(w,h,d)=k['p'],k['t']; X,Y,Z=x+w,y+h,z+d
            for f,o,a,b in[('frente',(x,y,z),(w,0,0),(0,h,0)),('tras',(X,y,Z),(-w,0,0),(0,h,0)),('dir',(x,y,Z),(0,0,-d),(0,h,0)),('esq',(X,y,z),(0,0,d),(0,h,0)),('cima',(x,y,Z),(w,0,0),(0,0,-d)),('baixo',(x,Y,Z),(w,0,0),(0,0,-d))]:
                if f in k['fs']: q=k['fs'][f]; yield t2+g(o),g(a),g(b),(0,0,q.shape[1],q.shape[0]),q,k['luz']
        yield from quads(p['f'],R2,t2)
FUNDO=(96,120,140)
def vista(yaw,pitch): return rot((pitch,0,0))@rot((0,yaw,0))
def limites(ps,yaw,pitch=10):
    A=vista(yaw,pitch); p=np.array([A@(o+v) for o,a,b,_,T,_ in quads(ps) for v in(0*a,a,b,a+b)]); return p.min(0),p.max(0)
def foto(ps,yaw,esc,L=(480,480),pitch=10,centro=None,ss=2,sombra=None):
    A=vista(yaw,pitch); W,H=L[0]*ss,L[1]*ss; e=esc*ss
    if centro is None: mn,mx=limites(ps,yaw,pitch); centro=((mn[0]+mx[0])/2,(mn[1]+mx[1])/2)
    img=np.zeros((H,W,3))+FUNDO; zb=np.full((H,W),1e9); half=np.array([W/2,H/2])
    if sombra:
        c=A@np.array([sombra[1],24,sombra[2]],float); yy,xx=np.mgrid[0:H,0:W]; X=(xx-W/2)/e-(c[0]-centro[0]); Yy=((yy-H/2)/e-(c[1]-centro[1]))/np.sin(np.radians(pitch)); d=np.hypot(X,Yy)/sombra[0]; img*=(1-.28*np.clip((1-d)*4,0,1))[...,None]
    for o,a,b,(tu,tv,tw,th),T,lz in quads(ps):
        o,a,b=A@o,A@a,A@b; o=o-np.array([centro[0],centro[1],0]); n=np.cross(a,b); n=n/(np.linalg.norm(n)+1e-9); pt=np.array([o,o+a,o+a+b,o+b])[:,:2]*e+half
        x0,y0=np.maximum(np.floor(pt.min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(pt.max(0)).astype(int),(W,H)); det=a[0]*b[1]-a[1]*b[0]
        if x1<=x0 or y1<=y0 or abs(det)<1e-9: continue
        yy,xx=np.mgrid[y0:y1,x0:x1]; px=(xx+.5-W/2)/e-o[0]; py=(yy+.5-H/2)/e-o[1]; s=(px*b[1]-py*b[0])/det; t=(a[0]*py-a[1]*px)/det; z=o[2]+s*a[2]+t*b[2]
        ix=np.floor(tu+np.clip(s,0,.9999)*tw+(-1e-6 if tw<0 else 0)).astype(int); tx=T[np.clip(np.floor(tv+np.clip(t,0,.9999)*th).astype(int),0,T.shape[0]-1),np.clip(ix,0,T.shape[1]-1)]
        ok=(s>=0)&(s<1)&(t>=0)&(t<1)&(tx[...,3]>100)&(z<zb[y0:y1,x0:x1]-1e-6); luz=.9+.24*abs(n@np.array([.35,-.75,-.55])) if lz else .72+.42*abs(n@np.array([.35,-.75,-.55]))
        img[y0:y1,x0:x1][ok]=np.clip(tx[...,:3]*luz,0,255)[ok]; zb[y0:y1,x0:x1][ok]=z[ok]
    im=Image.fromarray(img.astype(np.uint8)); return im.resize(L,Image.BOX) if ss>1 else im
def cabe(ps,L,yaws=(0,35,205),pitch=10,m=26): return min(min((L[0]-m)/(b[0]-a[0]),(L[1]-m)/(b[1]-a[1])) for y in yaws for a,b in[limites(ps,y,pitch)])
def fonte(t,n=True): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if n else ''),t)
