#!/usr/bin/env python3
"""Desenhista dos mutantes futuros: parte dos modelos e texturas do próprio Minecraft, lidos do jogo na hora (nada é copiado para o mod).
modelos.json sai do Extrai.java. Variáveis: MODELOS (json) e MCJAR (minecraft-1.20.1-client.jar)."""
import os,sys,json,copy,zipfile,subprocess,zlib,struct,numpy as np
MOD=json.load(open(os.environ['MODELOS'])); JAR=zipfile.ZipFile(os.environ['MCJAR']); TX={}
def tex(n):
    """'zombie/zombie' = bicho; 'b:stone' = bloco; 'i:apple' = item; 'b:vine*6a9a3a' = tingido"""
    if n in TX: return TX[n]
    c,_,cor=n.partition('*'); q={'b:':'block/','i:':'item/'}.get(c[:2]); f='assets/minecraft/textures/'+(q+c[2:] if q else 'entity/'+c)+'.png'; d=JAR.read(f)
    w,h=struct.unpack('>II',d[16:24]); r=subprocess.run(['convert','png:-','-depth','8','rgba:-'],input=d,capture_output=True).stdout
    a=np.frombuffer(r,np.uint8).reshape(h,w,4).astype(float).copy()
    if q and h>w: a=a[:w]
    if cor: a[...,:3]*=np.array([int(cor[i:i+2],16) for i in(0,2,4)])/255
    TX[n]=a; return a
def rot(r):
    x,y,z=np.radians(r); cx,sx,cy,sy,cz,sz=np.cos(x),np.sin(x),np.cos(y),np.sin(y),np.cos(z),np.sin(z)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def V(s): return (s,)*3 if not isinstance(s,(tuple,list)) else tuple(s)
# ---- peças: p posição, r rotação, s escala de tudo, e escala só das caixas, q faces, tx textura, f filhos, luz brilha, a transparência
def pc(p=(0,0,0),r=(0,0,0),s=1,*f,q=(),tx=None,luz=0,a=1,e=1): return dict(p=list(p),r=list(r),s=V(s),e=V(e),q=list(q),tx=tx,f={'x%d'%i:k for i,k in enumerate(f)},luz=luz,a=a)
def m(nome,tx,s=1,p=(0,0,0),luz=0,a=1):
    def c(o): return dict(p=list(o['p']),r=list(o['r']),s=(1,1,1),e=(1,1,1),q=[(tx,np.array(q,float)) for q in o['q']],tx=None,f={k:c(v) for k,v in o['f'].items()},luz=luz,a=a)
    r=c(MOD[nome if '#' in nome else nome+'#main']); r['s']=V(s); r['p']=list(p); return r
def g(t,n):
    for k,v in t['f'].items():
        if k==n: return v
        z=g(v,n) if v['f'] else None
        if z is not None: return z
def mx(t,n,p=None,r=None,s=None,e=None,dp=None,dr=None):
    """mexe numa peça: p/r trocam, dp/dr somam, s aumenta com os filhos, e aumenta só ela"""
    o=g(t,n); assert o is not None,n
    if p: o['p']=list(p)
    if r: o['r']=list(r)
    if dp: o['p']=[a+b for a,b in zip(o['p'],dp)]
    if dr: o['r']=[a+b for a,b in zip(o['r'],dr)]
    if s: o['s']=V(s)
    if e: o['e']=V(e)
    return o
def tira(t,*ns):
    for n in ns:
        for k in list(t['f']):
            if k==n: del t['f'][k]
            else: tira(t['f'][k],n)
    return t
def poe(o,*fs):
    for k in fs: o['f']['n%d'%len(o['f'])]=k
    return o
def corta(o,de,ate=1):
    """usa só uma faixa da textura nos lados (de 0 a 1, de cima para baixo): ex. braço sem a manga"""
    n=[]
    for tx,q in o['q']:
        q=q.copy(); 
        if abs(q[0,1]-q[2,1])>1e-6: v0,v1=q[0,4],q[2,4]; q[0,4]=q[1,4]=v0+(v1-v0)*de; q[2,4]=q[3,4]=v0+(v1-v0)*ate
        n.append((tx,q))
    if de>0:      # tampa de cima igual à pele do lado
        l=next(q for _,q in n if abs(q[0,1]-q[2,1])>1e-6)
        for i,(tx,q) in enumerate(n):
            if abs(q[0,1]-q[2,1])<=1e-6: q[:,3:]=l[:,3:]
    o['q']=n; return o
def copia(t,n): return copy.deepcopy(g(t,n))
def cx(tx,x,y,z,w,h,d,k=1,uv=None):
    """caixa de bloco: a textura do bloco na medida do pixel (k estica)"""
    X,Y,Z=x+w,y+h,z+d; r=[]
    for o,a,b in(((x,y,z),(w,0,0),(0,h,0)),((X,y,Z),(-w,0,0),(0,h,0)),((x,y,Z),(0,0,-d),(0,h,0)),((X,y,z),(0,0,d),(0,h,0)),((x,y,Z),(w,0,0),(0,0,-d)),((x,Y,Z),(w,0,0),(0,0,-d))):
        o,a,b=(np.array(i,float) for i in(o,a,b)); la,lb=(min(16,max(1,np.linalg.norm(i)/k)) for i in(a,b)); u0,v0=uv or (0,0)
        if np.linalg.norm(a)<1e-6 or np.linalg.norm(b)<1e-6: continue
        u=lambda i,j:[(u0+i*la)/16,(v0+j*lb)/16]; r.append((tx,np.array([[*(o+a),*u(1,0)],[*o,*u(0,0)],[*(o+b),*u(0,1)],[*(o+a+b),*u(1,1)]])))
    return r
def bl(tx,w,h=None,d=None,p=(0,0,0),r=(0,0,0),luz=0,a=1,k=1,uv=None,ay=.5):
    """bloco centrado em x e z; ay: onde fica a origem na altura (0 topo, 1 base)"""
    h=w if h is None else h; d=w if d is None else d; return pc(p,r,q=cx(tx,-w/2,-h*ay,-d/2,w,h,d,k,uv),luz=luz,a=a)
def fig(tx,w,h=None,p=(0,0,0),r=(0,0,0),luz=0,uv=(0,0,1,1),ay=1,a=1):
    """figura plana, de pé"""
    h=h or w; u,v,U,W=uv; y=-h*ay; q=(tx,np.array([[w/2,y,0,U,v],[-w/2,y,0,u,v],[-w/2,y+h,0,u,W],[w/2,y+h,0,U,W]],float)); return pc(p,r,q=[q],luz=luz,a=a)
def cruz(tx,w,h=None,p=(0,0,0),r=(0,0,0),luz=0,ay=1): return pc(p,r,1,fig(tx,w,h,r=(0,45,0),luz=luz,ay=ay),fig(tx,w,h,r=(0,-45,0),luz=luz,ay=ay))
def it(nome,l=16,p=(0,0,0),r=(0,0,0),cabo=(8,8),luz=0,esp=1):
    """item com espessura, de frente; cabo = pixel que fica na origem"""
    t=tex('i:'+nome); e=l/16; qs=[]
    for y in range(16):
        for x in range(16):
            if t[y,x,3]<100: continue
            for tt,q in cx('i:'+nome,(x-cabo[0])*e,(y-cabo[1])*e,-e*esp/2,e,e,e*esp): q=q.copy(); q[:,3]=(x+.5)/16; q[:,4]=(y+.5)/16; qs.append((tt,q))
    return pc(p,r,q=qs,luz=luz)
def dente(l,e,p,r=(0,0,0),tx='b:bone_block_side'): return pc(p,r,1,bl(tx,e,l*.6,e,ay=0),bl(tx,e*.6,l*.45,e*.6,p=(0,l*.55,0),ay=0))
def espinho(l,e,p,r=(0,0,0),tx='b:bone_block_side',luz=0): return pc(p,r,1,bl(tx,e,l*.5,e,ay=1,luz=luz),bl(tx,e*.7,l*.35,e*.7,p=(0,-l*.45,0),ay=1,luz=luz),bl(tx,e*.4,l*.3,e*.4,p=(0,-l*.75,0),ay=1,luz=luz))
def lados(f): return [f(-1),f(1)]
# ---- foto
def faces(p,M=np.eye(3),t=np.zeros(3)):
    t2=t+M@np.array(p['p'],float); M2=M@rot(p['r'])@np.diag(p['s'])
    for tx,q in p['q']: yield tx,(q[:,:3]*np.array(p['e']))@M2.T+t2,q[:,3:],p['luz'],p['a']
    for k in p['f'].values(): yield from faces(k,M2,t2)
FUNDO=np.array([96,120,140.])
def foto(t,yaw,esc=None,L=460,alt=400,larg=420,pitch=9):
    W=rot((pitch,0,0))@rot((0,yaw,0)); fs=[(tx,v@W.T,uv,l,a) for tx,v,uv,l,a in faces(t)]; P=np.concatenate([f[1] for f in fs]); mn,ma=P.min(0),P.max(0); c=(mn+ma)/2
    if esc is None: esc=min(alt/(ma[1]-mn[1]),larg/(ma[0]-mn[0]))
    img=np.zeros((L,L,3))+FUNDO; zb=np.full((L,L),1e9)
    for tx,v,uv,luz,al in sorted(fs,key=lambda f:(f[4]<1,-f[1][:,2].mean() if f[4]<1 else 0)):
        T=tex(tx); v=v-[c[0],c[1],0]; o,a,b=v[1],v[0]-v[1],v[2]-v[1]; n=np.cross(a,b); n=n/(np.linalg.norm(n)+1e-9); pt=v[:,:2]*esc+L/2
        x0,y0=np.maximum(np.floor(pt.min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(pt.max(0)).astype(int),L); det=a[0]*b[1]-a[1]*b[0]
        if x1<=x0 or y1<=y0 or abs(det)<1e-9: continue
        yy,xx=np.mgrid[y0:y1,x0:x1]; px=(xx+.5-L/2)/esc-o[0]; py=(yy+.5-L/2)/esc-o[1]; s=(px*b[1]-py*b[0])/det; r=(a[0]*py-a[1]*px)/det; z=o[2]+s*a[2]+r*b[2]
        U=uv[1]+np.clip(s,.0001,.9999)[...,None]*(uv[0]-uv[1])+np.clip(r,.0001,.9999)[...,None]*(uv[2]-uv[1]); H,Wd=T.shape[:2]
        tx_=T[np.clip((U[...,1]*H).astype(int),0,H-1),np.clip((U[...,0]*Wd).astype(int),0,Wd-1)]
        ok=(s>=0)&(s<1)&(r>=0)&(r<1)&(tx_[...,3]>(20 if al<1 else 100))&(z<zb[y0:y1,x0:x1]-1e-6); k=1.12 if luz else .72+.42*abs(n@np.array([.35,-.75,-.55])); cor=np.clip(tx_[...,:3]*k,0,255)
        J=img[y0:y1,x0:x1]; J[ok]=cor[ok]*al+J[ok]*(1-al)
        if al==1: zb[y0:y1,x0:x1][ok]=z[ok]
    return img,esc
def png(c,a):
    a=np.clip(a,0,255).astype(np.uint8); h,w=a.shape[:2]; k=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(c,'wb').write(b'\x89PNG\r\n\x1a\n'+k(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+k(b'IDAT',zlib.compress(b''.join(b'\0'+a[y].tobytes() for y in range(h)),6))+k(b'IEND',b''))
def linha(orig,mut,nome,sai,vistas=(0,35,205),tam=1,L=460):
    """original na mesma escala (quando couber) e o mutante em três vistas"""
    e=min(foto(mut,y,L=L,alt=L*.88,larg=L*.92)[1] for y in vistas); fs=([foto(orig,35,esc=min(e*tam,foto(orig,35,L=L,alt=L*.88,larg=L*.92)[1]),L=L)[0]] if orig else [])+[foto(mut,y,esc=e,L=L)[0] for y in vistas]
    c=f'{sai}/{nome}.png'; png(c,np.concatenate(fs,1)); return c
def folha(sai,arq,itens):
    """itens: (png, legenda)"""
    ts=[]
    for i,(c,l) in enumerate(itens):
        o=f'{sai}/_l{i}.png'; subprocess.run(['convert',c,'-font','DejaVu-Sans-Bold','-pointsize','24','-fill','white','-undercolor','#000000b0','-gravity','northwest','-annotate','+8+8',f' {l} ',o],check=True); ts.append(o)
    subprocess.run(['convert',*ts,'-append',f'{sai}/{arq}'],check=True)
    for o in ts: os.remove(o)
