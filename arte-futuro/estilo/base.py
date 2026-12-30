#!/usr/bin/env python3
"""Desenhista do guia de estilo: a modelagem de caixas da v1, com furos de verdade na pele, luz e blocos do jogo. Só imagens: nada vai para o mod."""
import sys,os,random,tempfile,subprocess
AQUI=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True; sys.path[:0]=[AQUI,AQUI+'/..',AQUI+'/../../arte']
import numpy as np, gerar, desenho
gerar.RES=tempfile.mkdtemp()                       # gerar.monta grava aqui, fora do mod
from modelos import C,P,par,M
from gerar import cor,LUZ
FURO='#ff00fe'; FUNDO=np.array([96,120,140.])
NEVE={}                                            # nome: (principal, sombra, fundo azul, claro)
PELE={}                                            # nome: (principal, sombra, claro, raro, contraste)
ACESO={}                                           # nome: (centro, beira, transparência)
BLOCO={'abobora':('pumpkin_side','pumpkin_top','pumpkin_top'),'grama':('grass_block_side','grass_block_top*79c05a','dirt'),'pedra_end':('end_stone',)*3,'pedra':('stone',)*3}
_v=gerar.pinta
def pinta(mat,face,w,h,rng):
    a=np.zeros((h,w,4)); yy,xx=np.mgrid[0:h,0:w]
    if mat in BLOCO:
        l,c,b=BLOCO[mat]; t=desenho.tex('b:'+('carved_pumpkin' if (mat,face)==('abobora','frente') else {'cima':c,'baixo':b}.get(face,l))); a[:]=t[:h,:w]; a[...,:3]*=LUZ[face]; a[...,3]=255; return a
    if mat in ACESO:
        c,b,al=ACESO[mat]; k=np.maximum(abs(xx+.5-w/2)/(w/2),abs(yy+.5-h/2)/(h/2)); k=np.clip(k+np.array([[rng.uniform(-.18,.18) for _ in range(w)] for _ in range(h)]),0,1)[...,None]
        a[...,:3]=cor(c)*(1-k)+cor(b)*k; a[...,3]=al; return a
    if mat in NEVE:                                # neve batida: placas largas e deitadas, sombra azul embaixo
        b,s,f,c=map(cor,NEVE[mat]); m=np.zeros((h,w,3))+b; topo=face=='cima'
        for tom,n in((s,w*h/34),(c,w*h/34)):
            for _ in range(int(n)): x,y=rng.randrange(-2,w),rng.randrange(0,h); l=rng.randrange(2,6); m[y,max(0,x):x+l]=tom; m[min(h-1,y+1),max(0,x+1):x+l-1]=tom
        if not topo and h>4:
            t=np.linspace(0,1,h)[:,None,None]**2*.55; m=m*(1-t)+f*t      # sombra azul só embaixo, sem listras
            m[-1]=m[-1]*.5+f*.5
        m*={'cima':1.0,'frente':.985,'dir':.95,'esq':.95,'tras':.94,'baixo':.80}[face]; m*=1+np.array([[rng.uniform(-.012,.012) for _ in range(w)] for _ in range(h)])[...,None]
        a[...,:3]=np.clip(m,0,255); a[...,3]=255; return a
    if mat not in PELE: return _v(mat,face,w,h,rng)
    b,s,c,r,f=PELE[mat]; b,s,c,r=map(cor,(b,s,c,r)); m=np.zeros((h,w,3))+b
    def nodoa(tom,n,k):                            # manchinhas de 2 a 5 pixels, com beirada em degrau
        for _ in range(int(n)):
            x,y=rng.randrange(-1,w),rng.randrange(-1,h)
            for dx,dy,l,q in((0,0,rng.randrange(1,4),1),(rng.randrange(-1,2),1,rng.randrange(1,4),1)): X,Y=max(0,x+dx),max(0,y+dy); m[Y:Y+q,X:max(X,x+dx+l)]=m[Y:Y+q,X:max(X,x+dx+l)]*(1-k)+tom*k
    nodoa(s,w*h/14,f); nodoa(c,w*h/16,f); nodoa(r,w*h/60,f*.8)
    m*=1+np.array([[rng.uniform(-.04,.04) for _ in range(w)] for _ in range(h)])[...,None]; m*=LUZ[face]
    if face not in('cima','baixo') and h>5: m*=(1.06-.22*yy/(h-1))[...,None]
    if w>3 and h>3: m*=np.where((xx==0)|(xx==w-1)|(yy==h-1),.88,1)[...,None]
    a[...,:3]=np.clip(m,0,255); a[...,3]=255; return a
gerar.pinta=pinta
def monta(nome,m):
    T,B=gerar.monta(nome,m); T[(T[...,:3]==cor(FURO)).all(-1)]=0
    for c in gerar.caixas(m['p']):
        if c['m'] in ACESO:
            for f in gerar.FACES: x,y,l,a=gerar.ret(f,*c['uv'],*c['t']); B[y:y+a,x:x+l]=T[y:y+a,x:x+l]; B[y:y+a,x:x+l,3]=255
    return m,T,B
def foto(mTB,yaw,esc=7,S=1200,pitch=10,sol=None):
    """devolve cor e máscara; recorte por pixel (como o jogo faz com furos) e transparências por último"""
    m,T,B=mTB; img=np.zeros((S,S,3))+FUNDO; zb=np.full((S,S),1e9); mk=np.zeros((S,S),bool); W=gerar.rot((pitch,0,0))@gerar.rot((0,yaw,0)); sol_,tr=[],[]
    for q in gerar.quads(m['p']):
        u,v,w,h=q[3]; al=T[v:v+h,u:u+w,3]; (tr if ((al>0)&(al<255)).any() else sol_).append(q)
    tr.sort(key=lambda q:-(W@(q[0]+q[1]/2+q[2]/2))[2])
    for q,mist in [(q,0) for q in sol_]+[(q,1) for q in tr]:
        o,a,b,(tu,tv,tw,th)=q; o=W@(o-np.array([0,2.,0])); a=W@a; b=W@b; n=np.cross(a,b); n=n/(np.linalg.norm(n)+1e-9); p=np.array([o,o+a,o+a+b,o+b])*esc+S/2
        x0,y0=np.maximum(np.floor(p[:,:2].min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(p[:,:2].max(0)).astype(int),S); det=a[0]*b[1]-a[1]*b[0]
        if x1<=x0 or y1<=y0 or abs(det)<1e-6: continue
        yy,xx=np.mgrid[y0:y1,x0:x1]; px=(xx+.5-S/2)/esc-o[0]; py=(yy+.5-S/2)/esc-o[1]; s=(px*b[1]-py*b[0])/det; t=(a[0]*py-a[1]*px)/det; z=o[2]+s*a[2]+t*b[2]
        iy=tv+np.clip((t*th).astype(int),0,th-1); ix=tu+np.clip((s*tw).astype(int),0,tw-1); tx=T[iy,ix]; bx=B[iy,ix]; ok=(s>=0)&(s<1)&(t>=0)&(t<1)&(tx[...,3]>0)&(z<zb[y0:y1,x0:x1]-1e-6)
        luz=.72+.28*abs(n@np.array([.35,-.75,-.55])); c=np.where(bx[...,3:]>0,np.maximum(tx[...,:3],bx[...,:3]),tx[...,:3]*luz); al=tx[...,3:]/255; i=img[y0:y1,x0:x1]; i[ok]=(i*(1-al)+c*al)[ok]; mk[y0:y1,x0:x1][ok]=True
        if not mist: zb[y0:y1,x0:x1][ok]=z[ok]
    return img,mk
def original(nome,tx,yaw,esc=7,S=1200):
    i,_=desenho.foto(desenho.m(nome,tx),yaw,esc=esc,L=S,pitch=10); return i,(abs(i-FUNDO).max(-1)>1)
def preta(im): i,k=im; o=i*0+FUNDO; o[k]=(12,14,18); return o,k
def fila(ims,alt,folga=34,base=30,larg=None):
    """põe as figuras lado a lado, todas com o pé na mesma linha, sem mudar a escala"""
    cs=[]
    for i,k in ims:
        y,x=np.where(k); r=i[y.min():y.max()+1,x.min():x.max()+1]; w=max(larg or 0,r.shape[1]+2*folga); c=np.zeros((alt,w,3))+FUNDO; X=(w-r.shape[1])//2; assert r.shape[0]+base<=alt,('mais alto que a folha',r.shape); c[alt-base-r.shape[0]:alt-base,X:X+r.shape[1]]=r; cs.append(c)
    return np.concatenate(cs,1),[c.shape[1] for c in cs]
def salva(cam,linhas):
    """linhas: (figuras, legendas, altura)"""
    fs=[(*fila(i,a),l) for i,l,a in linhas]; W=max(f[0].shape[1] for f in fs); tudo=[]; tx=[]; y=0
    for f,ls,l in fs:
        s=(W-f.shape[1])//2; q=np.zeros((f.shape[0],W,3))+FUNDO; q[:,s:s+f.shape[1]]=f; x=s
        for w,t in zip(ls,l): tx.append((x+w//2-W//2,y+10,t)); x+=w
        y+=f.shape[0]; tudo.append(q)
    desenho.png(cam,np.concatenate(tudo)); c=['convert',cam,'-font','DejaVu-Sans-Bold','-pointsize','20','-fill','white','-undercolor','#000000b0','-gravity','north']
    for x,y,t in tx: c+=['-annotate',f'{x:+d}+{y}',f' {t} ']
    subprocess.run(c+[cam],check=True); return cam
