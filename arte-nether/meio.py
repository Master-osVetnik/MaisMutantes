#!/usr/bin/env python3
"""Esqueleto Wither Mutante: meio do caminho até o Wither. Uso: meio.py <pasta> <pasta das referências>"""
import sys,os,numpy as np,gerar
from gerar import monta,foto,png,quads,MAT
from modelos import C,P,par,patas,olho
gerar.RES=os.path.join(os.path.dirname(os.path.abspath(__file__)),'saida')
MAT.update({'eo':('#3a3a3a',.09,'manchinhas','#565656'),'eo2':('#2b2b2b',.09,'manchinhas','#434343'),'wo':('#1d1d22',.10,'manchinhas','#3a3a46'),'pd':('#828282',.08,'manchinhas','#626262'),'cabo':('#5a3a26',.09,'liso',None),'dente':('#c8c8c8',.05,'liso',None)})
A='#9fdcff'
def espada(x,y): return [C(x-1,y,-6,2,2,9,'cabo'),C(x-3,y-1.5,-8,6,5,2,'pd'),C(x-1.5,y-1,-28,3,4,20,'pd'),C(x-1,y-.5,-31,2,3,3,'pd')]
# cabeça da esquerda dele: ainda de esqueleto. Cabeça da direita: já é de Wither, maior e acordada
ces=P('pescoco_e',(8,-14,0),(6,0,14),[C(-2,-5,-2,4,7,4,'eo2')],[P('cabeca_e',(0,-4,0),(-6,8,-9),[C(-6,-12,-6,12,12,12,'eo',('frente',2,5,3,3,'#0d0d0d'),('frente',7,5,3,3,'#0d0d0d'),('frente',5,8,2,2,'#0d0d0d'),('frente',2,10,8,1,'#161616'))])])
cwi=P('pescoco_d',(-9,-14,0),(6,0,-16),[C(-2.5,-6,-2.5,5,8,5,'wo')],[P('cabeca_d',(0,-5,0),(-6,-8,11),[C(-7,-14,-7,14,14,14,'wo',('frente',1,5,5,3,'#050507'),('frente',8,5,5,3,'#050507'),olho('frente',2,6,A,3,2),olho('frente',9,6,A,3,2),('frente',2,10,10,3,'#050507'),*[('frente',x,10,1,2,'#c9d6e2') for x in(3,5,8,10)])])])
M=dict(tam=(128,128),p=[P('corpo',(0,-8,0),(5,0,0),[
   C(-15,-16,-3,30,6,6,'wo'),C(-2.5,-11,-1,5,24,5,'eo2'),                                       # ombros já largos como os do Wither
   C(-9,-8,-4,18,3,9,'eo'),C(-8.5,-3,-4,17,3,9,'eo'),C(-8,2,-4,16,3,9,'eo'),                    # costelas
   C(-6,11,-3.5,12,5,7,'eo'),
   C(-3,-19,-3,6,4,6,'wo',('cima',1,1,4,4,A,'brilho'),('frente',2,1,2,3,A,'brilho')),          # broto da terceira cabeça
   C(-1.5,-6,-5,3,9,2,'wo',('frente',1,1,1,7,A,'brilho'))],                                      # rachadura azul no peito
   [ces,cwi,
    P('braco_d',(-14,-13,0),(-42,0,24),[C(-2,0,-2,4,22,4,'eo')]+espada(0,19)),
    P('braco_e',(14,-13,0),(-14,0,-14),[C(-2,0,-2,4,20,4,'wo'),C(-2.5,19,-3,5,4,6,'wo'),C(-2,23,-3,1,3,2,'dente'),C(0,23,-3,1,3,2,'dente')]),
    P('cauda',(0,12,4),(72,0,0),[C(-2,0,-2,4,9,4,'wo'),C(-1.5,9,-1.5,3,6,3,'wo'),C(-1,15,-1,2,4,2,'wo')])])]     # espinha virando cauda
  +patas([(4,6,0,[C(-2,0,-2,4,16,4,'eo'),C(-2.5,16,-4,5,2,7,'eo2')])]))
if __name__=='__main__':
    sai,ref=sys.argv[1:]; os.makedirs(sai,exist_ok=True)
    def le(n,h): a=np.fromfile(f'{ref}/{n}.rgba',np.uint8); return a.reshape(-1,64,4).astype(float)
    def cx(x,y,z,w,h,d,u,v): return dict(C(x,y,z,w,h,d,'x'),uv=(u,v))
    esq=dict(p=[P('c',(0,0,0),(0,0,0),[cx(-4,-8,-4,8,8,8,0,0),cx(-4,0,-2,8,12,4,16,16)],[P('bd',(-5,2,0),(-60,0,0),[cx(-1,-2,-1,2,12,2,40,16)]),P('be',(5,2,0),(0,0,0),[cx(-1,-2,-1,2,12,2,40,16)]),P('pd',(-2,12,0),(0,0,0),[cx(-1,0,-1,2,12,2,0,16)]),P('pe',(2,12,0),(0,0,0),[cx(-1,0,-1,2,12,2,0,16)])])])
    wit=dict(p=[P('o',(0,0,0),(0,0,0),[cx(-10,3.9,-.5,20,3,3,0,16)],[P('t',(-2,6.9,-.5),(12,0,0),[cx(0,0,0,3,10,3,0,22),*[cx(-4,y,.5,11,2,2,24,22) for y in(1.5,4,6.5)]],[P('r',(0,10,0),(36,0,0),[cx(0,0,0,3,6,3,12,22)])]),P('h',(0,0,0),(0,0,0),[cx(-4,-4,-4,8,8,8,0,0)]),P('hd',(-8,4,0),(0,0,0),[cx(-4,-4,-4,6,6,6,32,0)]),P('he',(10,4,0),(0,0,0),[cx(-4,-4,-4,6,6,6,32,0)])])])
    T,B=monta('esqueleto_wither',M); L=[('esq',esq,le('wither_skeleton',32),None,230),('meio',M,T,B,380),('wither',wit,le('wither',64),None,340)]
    for k,m,t,b,alto in L:
        b=np.zeros_like(t) if b is None else b; q=list(quads(m['p'])); ys=[(a[0]+v)[1] for a in q for v in(0,a[1],a[2],a[1]+a[2])]; alt=max(ys)-min(ys); meio=(max(ys)+min(ys))/2
        for p in m['p']: p['p']=(p['p'][0],p['p'][1]-meio+2,p['p'][2])
        for i,y in enumerate((0,32,205)): f=foto(m,t,b,y,480,alto/alt,8); png(f'{sai}/{k}{i}.png',np.concatenate([f,np.full(f.shape[:2]+(1,),255)],2))
        print(k,'altura',round(alt/16,1))
