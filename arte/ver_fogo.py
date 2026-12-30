#!/usr/bin/env python3
"""Desenha as faces que FogoTest gravou em build/fogo.txt. Uso: ver_fogo.py <jar do Minecraft> <saida.png>. Só para conferir: as texturas do jogo não vão para o mod.
Colunas: o defeito (tira lida num arquivo de um quadro só, como o GeckoLib deixa) e o conserto em três momentos da animação."""
import sys,os,zipfile,io,numpy as np
from PIL import Image,ImageDraw
A=os.path.dirname(os.path.abspath(__file__)); jar=zipfile.ZipFile(sys.argv[1]); S=420
def abre(n):
    if n[:6]=='nosso:': return np.array(Image.open(f'{A}/../src/main/resources/assets/maismutantes/textures/entity/nether/{n[6:]}').convert('RGBA'))
    if n=='colar': return np.array(Image.open(f'{A}/../src/main/resources/assets/maismutantes/textures/entity/nether/colar_osso_furioso.png').convert('RGBA'))
    return np.array(Image.open(io.BytesIO(jar.read('assets/minecraft/'+n.split(':')[1]))).convert('RGBA'))
quadros=[]; folha=[]
for l in open(f'{A}/../build/fogo.txt'):
    if l[:2]=='Q ': quadros.append((l[2:].strip(),[]))
    elif l[:2]=='F ': p=l.split(); quadros[-1][1].append((p[1],np.array(p[2:],float).reshape(4,5)))
    elif l[:2]=='T ': folha.append(l[2:].strip())
def monta(tempo):
    f=np.zeros((128,128,4),np.uint8)
    for i,t in enumerate(folha):
        T=abre(t); n=T.shape[0]//16; ritmo=8 if 'magma' in t else 10 if 'stem' in t else 1; q=tempo//ritmo%n
        f[i//8*16:i//8*16+16,i%8*16:i%8*16+16]=T[q*16:q*16+16]
    return f
def desenha(nome,faces,tempo,defeito):
    F=monta(tempo); esc=S/(5.6 if nome=='anel' else 1.3 if 'colar' in nome else 5.4); cx,cy=(0,{'anel':0,'blaze':.1}.get(nome,.35))
    im=np.zeros((S,S,3))+[96,122,143]; zb=np.full((S,S),1e9); a,b=np.radians({'anel':20,'blaze':200}.get(nome,160 if 'roda' in nome else 40 if 'manopla' in nome else 20 if 'colar' in nome else 235)),np.radians(12)
    for t,q in faces:
        T=F if t=='folha' else abre(t); uv0=q[:,3:].copy()
        if t=='folha' and defeito:
            i=int(uv0[:,1].mean()*8)*8+int(uv0[:,0].mean()*8); n=abre(folha[i]).shape[0]//16
            if n>1: uv0[:,1]=i//8/8+((uv0[:,1]*8-i//8)/n+(7+tempo)%n/n)/8       # altura dividida pelo número de quadros, num arquivo de um quadro só
        x,y,z=q[:,0]-cx,q[:,1],q[:,2]
        X=x*np.cos(a)+z*np.sin(a); Z=-x*np.sin(a)+z*np.cos(a); Y=(y-cy)*np.cos(b)+Z*np.sin(b); Z2=Z*np.cos(b)-(y-cy)*np.sin(b)
        P=np.stack([S/2+X*esc,S/2+Y*esc,Z2],1); n=np.cross(q[1,:3]-q[0,:3],q[2,:3]-q[0,:3]); n/=np.linalg.norm(n)+1e-9
        fogo=t=='folha' and 'fire' in folha[int(q[:,4].mean()*8)*8+int(q[:,3].mean()*8)]; luz=1 if fogo else .65+.35*abs(n[1])
        for tri in ((0,1,2),(0,2,3)):
            p=P[list(tri)]; uv=uv0[list(tri)]; d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
            if abs(d)<1e-6 or (nome!='anel' and t=='folha' and d>0): continue       # só a frente, como no jogo
            x0,x1=int(max(0,p[:,0].min())),int(min(S-1,p[:,0].max()+1)); y0,y1=int(max(0,p[:,1].min())),int(min(S-1,p[:,1].max()+1))
            if x1<=x0 or y1<=y0: continue
            gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
            w1=((gx-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(gy-p[0,1]))/d; w2=((p[1,0]-p[0,0])*(gy-p[0,1])-(gx-p[0,0])*(p[1,1]-p[0,1]))/d; w0=1-w1-w2
            ok=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6); zz=w0*p[0,2]+w1*p[1,2]+w2*p[2,2]
            u=np.floor((w0*uv[0,0]+w1*uv[1,0]+w2*uv[2,0])*T.shape[1]).astype(int)%T.shape[1]; v=np.floor((w0*uv[0,1]+w1*uv[1,1]+w2*uv[2,1])*T.shape[0]).astype(int)%T.shape[0]
            c=T[v,u]; sub=zb[y0:y1+1,x0:x1+1]; ok&=(c[...,3]>25)&(zz<sub); sub[ok]=zz[ok]; im[y0:y1+1,x0:x1+1][ok]=c[ok][:,:3]*luz
    i=Image.fromarray(im.astype('uint8')); ImageDraw.Draw(i).text((4,4),nome+('' if 'colar' in nome else ' ANTES (defeito)' if defeito else f' DEPOIS, tick {tempo}'),fill='white'); return i
bichos=[x for x in quadros if 'colar' not in x[0]]; f=Image.new('RGB',(S*4,S*(len(bichos)+3)))
for i,(n,q) in enumerate(x for x in quadros if 'colar' in x[0]): f.paste(desenha(n,q,0,False),(i%4*S,S*(len(bichos)+i//4)))
for j,(n,q) in enumerate(bichos):
    for i,(t,d) in enumerate(((0,True),(0,False),(5,False),(16,False))): f.paste(desenha(n,q,t,d),(i*S,j*S))
f.save(sys.argv[2])
