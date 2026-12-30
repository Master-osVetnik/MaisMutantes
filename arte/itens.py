#!/usr/bin/env python3
"""Ícones 16x16: traços grossos, sombreados, com contorno escuro automático. Uso: itens.py <pasta da conferência>"""
import os,sys,random
import numpy as np
from gerar import png,cor,RES
def novo(): return np.zeros((16,16,4))
def ponto(a,x,y,c):
    x,y=int(round(x)),int(round(y))
    if 0<=x<16 and 0<=y<16: a[y,x,:3]=np.clip(c,0,255); a[y,x,3]=255
def traco(a,ps,c,esp):
    """ps: pontos; esp: (início, fim) em raio. Claro em cima à esquerda, escuro embaixo à direita."""
    c=cor(c); n=len(ps)-1
    for i in range(n):
        (x0,y0),(x1,y1)=ps[i],ps[i+1]
        for k in range(25):
            t=k/24; g=(i+t)/n; r=esp[0]+(esp[1]-esp[0])*g; X,Y=x0+(x1-x0)*t,y0+(y1-y0)*t
            for yy in range(16):
                for xx in range(16):
                    dx,dy=xx-X,yy-Y
                    if dx*dx+dy*dy<=r*r: ponto(a,xx,yy,c*(1-.13*(dx+dy)/max(r,.7)))
def elipse(a,cx,cy,rx,ry,c):
    c=cor(c)
    for y in range(16):
        for x in range(16):
            dx,dy=(x-cx)/rx,(y-cy)/ry
            if dx*dx+dy*dy<=1: ponto(a,x,y,c*(1-.2*(dx+dy)))
def pts(a,c,*ps):
    for x,y in ps: ponto(a,x,y,cor(c))
def fim(a,nome):
    m=a[...,3]>0; b=a.copy()
    for y in range(16):
        for x in range(16):
            if not m[y,x]:
                viz=[a[j,i,:3] for i,j in((x-1,y),(x+1,y),(x,y-1),(x,y+1)) if 0<=i<16 and 0<=j<16 and m[j,i]]
                if viz: b[y,x,:3]=np.mean(viz,0)*.33; b[y,x,3]=255
    r=random.Random(nome)
    for y in range(16):
        for x in range(16):
            if m[y,x]: b[y,x,:3]=np.clip(b[y,x,:3]*r.uniform(.94,1.06),0,255)
    return b
I={}
a=novo(); traco(a,[(3,12),(7,11),(11,8),(12,3)],'#e2d8ba',(2.6,.6)); traco(a,[(2,13),(4,12)],'#6b4a36',(2.1,2.3)); pts(a,'#ff3a24',(5,10),(8,9)); I['chifre_touro']=a
a=novo(); elipse(a,7.5,8.3,4.6,5.7,'#f3ead6'); pts(a,'#e2492a',(6,4),(7,5),(6,6),(7,7),(9,7),(8,8),(9,9),(5,9),(6,10),(8,11),(10,11)); pts(a,'#ffc63a',(7,6),(8,9),(8,10),(5,8)); I['ovo_explosivo']=a
a=novo(); traco(a,[(11,3),(13,1.6)],'#efe6cf',(1.4,1.5)); traco(a,[(5.5,10),(9.5,5.5)],'#c0633f',(4.3,2.2)); pts(a,'#e79a6c',(4,8),(5,7),(6,6),(5,8)); pts(a,'#7e3520',(8,11),(7,12),(9,9)); I['pernil_mutante']=a
a=novo(); elipse(a,7.5,8,5.4,5,'#efece4'); pts(a,'#c9c3b7',(5,7),(6,8),(9,6),(10,9),(6,11),(8,11)); pts(a,'#4fd8ff',(8,4),(7,5),(7,6),(8,7),(9,8),(8,9),(7,10),(4,9),(11,7)); pts(a,'#ffffff',(8,5),(8,8)); I['la_estatica']=a
a=novo(); traco(a,[(7.5,3),(7.5,9)],'#4fb4ea',(1.8,4)); traco(a,[(3,11),(12,11)],'#a5ecff',(1.2,1.2)); traco(a,[(7.5,13),(7.5,13.4)],'#f4ffff',(1.1,1.1)); pts(a,'#fff0f4',(6,5),(8,5),(5,6),(6,6),(7,6),(8,6),(9,6),(6,7),(7,7),(8,7),(7,8)); pts(a,'#ff9fb8',(8,6),(9,6),(8,7),(7,8)); I['sino_allay']=a
a=novo(); traco(a,[(11,2),(8,7),(6,10)],'#93755a',(2.2,2.9)); traco(a,[(6,11),(3,12)],'#cdb79c',(2.7,1.9)); pts(a,'#f7f1dd',(1,11),(1,13),(3,14)); pts(a,'#c98a80',(6,12),(5,13),(7,12)); I['pe_coelho']=a
a=novo(); traco(a,[(3,13),(5,11)],'#2c211e',(1.5,1.6)); traco(a,[(4,9),(7,12)],'#e3a22e',(1.1,1.1)); traco(a,[(6,10),(13,3)],'#3a2c28',(1.9,.6)); pts(a,'#7ee03a',(13,2),(12,3),(11,4),(9,6)); pts(a,'#efe6cf',(8,7),(10,5)); I['ferrao_mutante']=a
a=novo(); traco(a,[(3,4),(4,9),(8,11.5),(12.5,9)],'#8c7a5e',(1.0,3.0)); pts(a,'#54452f',(3,7),(4,8),(6,9),(6,11),(8,10),(8,12),(10,9),(10,12)); pts(a,'#2a2018',(13,8),(13,9),(13,10),(14,9)); I['trombeta_cabra']=a
a=novo(); traco(a,[(3,13),(8,13),(11,10),(9,6),(5,6),(4,3)],'#5b708d',(2.4,.9)); pts(a,'#efc3ba',(6,12),(9,11),(9,8),(7,6),(5,5)); pts(a,'#7b3f63',(4,13),(11,11),(10,8)); I['tentaculo_mutante']=a
a=novo(); elipse(a,7.5,8,6,5.6,'#4c8f46'); [traco(a,p,'#2b5a28',(.5,.5)) for p in([(7.5,3),(7.5,13)],[(2,8),(13,8)],[(4,4),(5,8),(4,12)],[(11,4),(10,8),(11,12)])]; pts(a,'#a8b765',(5,5),(10,5),(5,10),(10,10),(7,7)); I['casco_mutante']=a
a=novo(); traco(a,[(7.5,4),(7.5,12)],'#e6d6a8',(3.6,3.6)); traco(a,[(4,2.5),(11,2.5)],'#cbb580',(1.2,1.2)); traco(a,[(4,13),(11,13)],'#cbb580',(1.2,1.2)); [pts(a,'#6b543a',*[(x,y) for x in range(5,5+l)]) for y,l in((5,6),(7,5),(9,3))]; pts(a,'#2fd860',(9,9),(10,9),(9,10),(10,10)); pts(a,'#9dffb8',(9,9)); I['contrato_aldeao']=a
a=novo(); elipse(a,7,9.5,4.4,4.2,'#4a3d37'); traco(a,[(9,6),(12,3)],'#c9c4c0',(1.4,.8)); pts(a,'#f4f2f0',(13,2),(12,2),(13,4),(14,3),(5,8),(6,9)); pts(a,'#c01818',(7,9),(7,11),(6,10),(8,10),(7,10)); I['glandula_teia']=a
a=novo(); traco(a,[(3,13),(5,10),(9,8)],'#d9772b',(1.6,3.3)); traco(a,[(10,7),(12.5,3)],'#f2ece2',(2.9,.8)); pts(a,'#5affd0',(5,9),(7,7),(9,5),(11,8),(8,10)); I['cauda_espectral']=a
a=novo(); traco(a,[(4,13),(3,7),(5.5,3.5),(9.5,3.5),(12,7),(11,13)],'#7a55e0',(1.5,1.5)); pts(a,'#e4dcff',(4,11),(3,8),(5,5),(10,5),(12,8),(11,11),(7,3)); I['ferradura_mutante']=a
if __name__=='__main__':
    grade=[]
    for n,a in I.items(): b=fim(a,n); png(f'{RES}/textures/item/{n}.png',b); grade.append(np.kron(b[...,:3]*(b[...,3:]/255)+np.array([139,139,139])*(1-b[...,3:]/255),np.ones((8,8,1))))
    f=np.concatenate([np.concatenate(grade[i:i+7],1) for i in(0,7)],0); png(sys.argv[1]+'/itens.png',np.concatenate([f,np.full(f.shape[:2]+(1,),255)],2))
