#!/usr/bin/env python3
"""Mutantes da v2 no estilo da v1: modelados do zero, só as cores do bicho original, um exagero no corpo. Uso: novo.py <pasta> [nomes]"""
import sys,os,random,tempfile
AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[AQUI,AQUI+'/../arte']
import numpy as np, gerar
from modelos import C,P,par
gerar.RES=tempfile.mkdtemp()                              # nada vai para dentro do mod
from gerar import cor,LUZ
N={}
# ---- pele: cor principal, sombra e claro em manchas grandes e suaves (nada de xadrez)
PELE={'cr':('#55ab42','#3b8a35','#7cc665'),'cr_claro':('#86c96e','#66b053','#a3d98d'),'cr_escuro':('#2f7030','#235626','#418a3c'),'cr_pe':('#26472a','#1a331e','#355c37')}
_velha=gerar.pinta
def pinta(mat,face,w,h,rng):
    if mat not in PELE: return _velha(mat,face,w,h,rng)
    b,s,c=map(cor,PELE[mat]); yy,xx=np.mgrid[0:h,0:w]; a=np.zeros((h,w,4)); m=np.zeros((h,w,3))+b
    for tom,n,f in((s,w*h/60,.75),(c,w*h/75,.6)):
        for _ in range(max(1,round(n))):
            cx,cy,rx,ry=rng.uniform(0,w),rng.uniform(0,h),rng.uniform(1.4,3.4),rng.uniform(1.2,2.6); k=(abs(xx+.5-cx)/rx+abs(yy+.5-cy)/ry<1.15)[...,None]*f; m=m*(1-k)+tom*k
    r=np.array([[rng.uniform(-.045,.045) for _ in range(w)] for _ in range(h)]); m=m*(1+r[...,None])*LUZ[face]
    if face not in('cima','baixo') and h>5: m*=(1.06-.24*yy/(h-1))[...,None]
    if w>3 and h>3: m*=np.where((xx==0)|(xx==w-1)|(yy==h-1),.9,1)[...,None]
    a[...,:3]=np.clip(m,0,255); a[...,3]=255; return a
gerar.pinta=pinta
def racha(face,w,h,x,y,passos,seed,luz='#d9ff8f',ramo=.3):
    """rachadura acesa que anda para baixo em ziguezague, com beirada escura"""
    r=random.Random(seed); e=[];b=[]
    def anda(x,y,n,d):
        for i in range(n):
            if not(1<=x<w-1 and 0<=y<h): return
            b.append((x,y))
            if i in(3,7) and r.random()<ramo*2: anda(x-d,y+1,n//2-1,-d)
            if r.random()<.62: x+=d
            if r.random()<.18: d=-d
            y+=1
    anda(x,y,passos,1 if x<w/2 else -1); s=set(b); bd={(x+i,y+j) for x,y in s for i,j in((1,0),(-1,0))}-s
    return [(face,x,y,1,1,'#1f4a22') for x,y in sorted(bd) if 0<=x<w and 0<=y<h]+[(face,x,y,1,1,luz,'brilho') for x,y in sorted(s)]
# ---- Creeper: a pressão da explosão
def creeper():
    PT='#0f1a10'; LZ='#d9ff8f'
    def perna(n,x,y,z,ry,l,ang,sh):
        k=np.radians(ang); jy=y+l*np.cos(k); c=(20-jy)/np.cos(np.radians(sh)); q=int(c*.5)
        return P('perna_e%s'%n,(x,y,z),(ang,ry,0),[C(-4,-2,-4,8,l+3,8,'cr')],[P('canela_e%s'%n,(0,l,0),(sh-ang,0,0),[C(-3.5,-3,-3.5,7,q+4,7,'cr'),C(-3,q,-3,6,int(np.ceil(c))-q,6,'cr_escuro')],
            [P('pe_e%s'%n,(0,c,0),(-sh,0,0),[C(-4,0,-5,8,4,9,'cr_pe')])])])
    cabeca=P('cabeca',(0,-8,-2),(-44,0,0),[
        C(-8,-12,-10,16,15,14,'cr',('frente',2,4,4,4,PT),('frente',10,4,4,4,PT),('frente',4,6,2,1,LZ,'brilho'),('frente',3,5,2,1,LZ,'brilho'),('frente',10,6,2,1,LZ,'brilho'),('frente',11,5,2,1,LZ,'brilho'),
          ('frente',6,8,4,3,PT),('frente',4,10,8,3,PT),('frente',4,13,2,2,PT),('frente',10,13,2,2,PT),('frente',7,11,2,2,LZ,'brilho')),
        C(-7,-10,-11,5,2,2,'cr_escuro'),C(2,-10,-11,5,2,2,'cr_escuro'),C(-6,-13,-7,12,1,9,'cr')])
    pescoco=P('pescoco',(0,-13,0),(26,0,0),[C(-5,-10,-5,10,13,10,'cr',*racha('tras',10,13,4,1,10,5))],[cabeca])
    peito=P('peito',(0,-8,0),(18,0,0),[C(-9,-15,-7,18,17,15,'cr',*racha('esq',15,17,4,2,14,2),*racha('dir',15,17,10,2,14,3),*racha('tras',18,17,5,2,14,8)),C(-6,-17,-2,12,6,11,'cr_escuro'),C(-7,-13,-8,14,14,2,'cr_claro',*racha('frente',14,14,4,1,13,4))],[pescoco])
    corpo=P('corpo',(0,8,3),(-8,0,0),[C(-8,-9,-8,16,14,16,'cr',*racha('esq',16,14,9,2,11,6),*racha('dir',16,14,6,2,11,7)),C(-6,-7,-9,12,12,2,'cr_claro'),C(-6,5,-6,12,3,12,'cr_escuro')],[peito])
    return dict(tam=(128,128),p=[corpo]+par(perna('0',5,9,-3,-52,13,-124,-8))+par(perna('1',5,9,8,-126,13,-122,-8)))
N['creeper']=(creeper,('creeper','creeper/creeper'),'Creeper Mutante')
def tira(k,sai,S=560,esc=7.4,vistas=(20,50,90,205)):
    import desenho
    f,o,l=N[k]; m=f(); T,B=gerar.monta(k,m); m['p']=[P('raiz',(0,9,0),(0,0,0),[],m['p'])]
    im=[desenho.foto(desenho.m(*o),35,esc=esc,L=S)[0]]+[gerar.foto(m,T,B,y,S,esc,10) for y in vistas]; c=f'{sai}/novo_{k}.png'; desenho.png(c,np.concatenate(im,1)); return c
if __name__=='__main__':
    for k in(sys.argv[2:] or N): print(tira(k,sys.argv[1]))
