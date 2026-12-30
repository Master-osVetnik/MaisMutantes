#!/usr/bin/env python3
"""Desenha as poses que ModeloBestaTest gravou. Uso: ver_hoglin_zoglin.py <jar do Minecraft> <saida.png>. Só para conferir: as texturas do jogo não vão para o mod."""
import sys,os,zipfile,io,numpy as np
from PIL import Image,ImageDraw
A=os.path.dirname(os.path.abspath(__file__)); jar=zipfile.ZipFile(sys.argv[1]); cache={}
def tex(n,q):
    if n=='pele': f=open(f'{A}/../src/main/resources/assets/maismutantes/textures/entity/nether/{q}.png','rb')
    else: f=io.BytesIO(jar.read('assets/minecraft/'+n.split(':')[1]))
    if (n,q) not in cache: cache[n,q]=np.array(Image.open(f).convert('RGBA'))[:16 if '/block/' in n else None]       # das tiras animadas, o primeiro quadro
    return cache[n,q]
S=300; quadros=[]; atual=None
for l in open(f'{A}/../build/bestas.txt'):
    if l.startswith('Q '): atual=(l[2:].strip(),[]); quadros.append(atual)
    elif l.startswith('F '): p=l.split(); atual[1].append((p[1],np.array(p[2:],float).reshape(4,5)))
def desenha(nome,faces):
    peq=not nome.startswith(('hog','zog')); esc=S*.95 if peq else S/5.2
    im=np.zeros((S,S,3))+[60,66,80]; zb=np.full((S,S),1e9); a,b=np.radians(-125 if not peq else 215 ),np.radians(18)
    for t,q in faces:
        T=tex(t,nome); x,y,z=q[:,0],q[:,1],q[:,2]
        X=x*np.cos(a)+z*np.sin(a); Z=-x*np.sin(a)+z*np.cos(a); Y=y*np.cos(b)+Z*np.sin(b); Z2=Z*np.cos(b)-y*np.sin(b)
        cy=(-.3 if 'elmo' in nome else .2) if peq else .35
        P=np.stack([S/2+X*esc,S/2+(Y-cy)*esc,Z2],1)
        for tri in ((0,1,2),(0,2,3)):
            p=P[list(tri)]; uv=q[list(tri),3:]; d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
            if abs(d)<1e-6: continue
            x0,x1=int(max(0,p[:,0].min())),int(min(S-1,p[:,0].max()+1)); y0,y1=int(max(0,p[:,1].min())),int(min(S-1,p[:,1].max()+1))
            if x1<=x0 or y1<=y0: continue
            gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
            w1=((gx-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(gy-p[0,1]))/d; w2=((p[1,0]-p[0,0])*(gy-p[0,1])-(gx-p[0,0])*(p[1,1]-p[0,1]))/d; w0=1-w1-w2
            ok=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6); zz=w0*p[0,2]+w1*p[1,2]+w2*p[2,2]
            u=np.clip((w0*uv[0,0]+w1*uv[1,0]+w2*uv[2,0])*T.shape[1],0,T.shape[1]-1).astype(int); v=np.clip((w0*uv[0,1]+w1*uv[1,1]+w2*uv[2,1])*T.shape[0],0,T.shape[0]-1).astype(int)
            c=T[v,u]; sub=zb[y0:y1+1,x0:x1+1]; ok&=(c[...,3]>100)&(zz<sub)
            n=np.cross(q[1,:3]-q[0,:3],q[2,:3]-q[0,:3]); n/=np.linalg.norm(n)+1e-9; s=1 if 'fire' in t else .65+.35*abs(n[1])
            sub[ok]=zz[ok]; im[y0:y1+1,x0:x1+1][ok]=c[ok][:,:3]*s
    if not peq:
        yy=int(S/2+(1.5*np.cos(b)-.35)*esc); im[yy:yy+1]=[120,120,120]
    i=Image.fromarray(im.astype('uint8')); ImageDraw.Draw(i).text((4,4),nome,fill='white'); return i
C=5; f=Image.new('RGB',(S*C,S*-(-len(quadros)//C)))
for i,(n,q) in enumerate(quadros): f.paste(desenha(n,q),(i%C*S,i//C*S))
f.save(sys.argv[2])
