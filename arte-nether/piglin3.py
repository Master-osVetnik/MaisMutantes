#!/usr/bin/env python3
"""Piglin Mutante com 2 braços: três ideias. Uso: piglin3.py <pasta> <referências>"""
import sys,os,numpy as np
from nether2 import *
import nether2 as N
sai,ref=sys.argv[1:3]; os.makedirs(sai,exist_ok=True); carrega(ref); p='piglin'
def bloco(tx,x,y,z,l): return dict(tx=tx,uv=(0,0),t0=(1,1,1),face=(0,0,16,16),p=(x,y,z),t=(l,l,l))
def ouro(tx,uv,x,y,z,w,h,d,s,g,esp=False):
    b=B(tx,uv,x,y,z,w,h,d,s,esp); b['p']=tuple(q-g for q in b['p']); b['t']=tuple(q+2*g for q in b['t']); return b
def deitada(l,cabo,rx=0,rz=0,ry=0): return P('arma',(0,0,0),(rx,ry,rz),item('crossbow_arrow',l,cabo))
V={}
# A: besteiro. Alto e magro, besta gigante nas duas mãos, feixe de lingotes nas costas
V['a']=('A: besteiro',[P('c',(0,-10,0),(3,0,0),ptro(p,(1.45,1.45,1.6)),[pcab(p,1.3,(-3,0,0),(0,0,-1),1.7),
   P('b1',(-7.5,2,-1),(-78,-24,0),pbra(p,-1,(1.35,1.3,1.35))),P('b2',(7.5,2,-1),(-82,34,0),pbra(p,1,(1.35,1.3,1.35))),
   P('m',(0,4,-13),(0,0,0),[],[P('m2',(0,0,0),(0,0,90),[],[P('m3',(0,0,0),(135,0,0),item('crossbow_arrow',30,(8,8)))])])])]+pernas(p,(1.3,1.45,1.3),3,7,2))
# B: rei do ouro. Armadura de ouro do jogo, blocos de ouro crescendo nos ombros e costas, espada enorme
g1,g2='gold_layer_1','gold_layer_2'
def arm(l): return pbra(p,l,(1.6,1.45,1.6))+[ouro(g1,(40,16),-3 if l<0 else -1,-2,-2,4,12,4,(1.6,1.45,1.6),1.1,l>0)]
def per(l,x): return P('p%d'%l,(x,7.6,0),(0,0,-3*l),pper(p,l,(1.5,1.4,1.5))+[ouro(g2,(0,16),-2,0,-2,4,12,4,(1.5,1.4,1.5),.75,l>0),ouro(g1,(0,16),-2,0,-2,4,12,4,(1.5,1.4,1.5),1.1,l>0)])
V['b']=('B: rei do ouro',[P('c',(0,-9.5,0),(4,0,0),ptro(p,(1.85,1.42,1.9))+[ouro(g1,(16,16),-4,0,-2,8,12,4,(1.85,1.42,1.9),1.2),bloco('gold_block',-3,1,4.5,8),bloco('gold_block',-7.5,6,4,6),bloco('gold_block',3,8,4,5)],
   [pcab(p,1.35,(-5,0,0),(0,0,-1),2),P('coroa',(0,-10.8,-1),(-5,0,0),[bloco('gold_block',x-1.3,-h,z-1.3,2.6) if 0 else dict(tx='gold_block',uv=(0,0),t0=(1,1,1),face=(0,0,16,16),p=(x-1.2,-h,z-1.2),t=(2.4,h,2.4)) for x,z,h in((-5.6,-4.2,4.5),(0,-4.8,6),(5.6,-4.2,4.5),(-5.6,4.2,4),(5.6,4.2,4),(0,4.8,4))]),
    P('b1',(-10,2.5,0),(-38,0,20),arm(-1),[dict(mao(13,'golden_sword',0,30,-1.5),r=(0,0,-40))]),P('b2',(10,2.5,0),(-12,0,-14),arm(1)),
    P('o1',(-12,-1,0),(0,20,12),[bloco('gold_block',-3.5,-4,-3.5,7)]),P('o2',(12.5,-1,0),(0,-15,-14),[bloco('gold_block',-3,-3.5,-3,6)])])]+[per(-1,-3.9),per(1,3.9)])
# C: cabeção. Presas e orelhas gigantes, espada numa mão e besta na outra
cb=pcab(p,2,(4,0,0),(0,5,-4),2)
for f,l in zip(cb['f'],(1,-1)): f['r']=(0,0,-48*l); f['c'][0]=B(p,(51,6) if l>0 else (39,6),0 if l>0 else -1,0,-2,1,5,4,(2,3,2.6))
V['c']=('C: cabeção',[P('c',(0,-1,1),(14,0,0),ptro(p,(1.75,1.0,1.9)),[cb,P('b1',(-9,4,0),(-42,0,24),pbra(p,-1,(1.5,1.35,1.5)),[dict(mao(13,'golden_sword',0,22,-1.5),r=(0,0,-45))]),
   P('b2',(9,4,0),(-62,0,-24),pbra(p,1,(1.5,1.35,1.5)),[P('mm',(1,14,0),(62,0,0),[],[P('m2',(0,0,0),(0,0,90),[],[P('m3',(0,0,0),(135,0,0),item('crossbow_arrow',18,(8,8)))])])])])]+pernas(p,(1.6,1.05,1.6),4,11.4,3))
for k,(r,m) in V.items():
    e=min(foto(m,y,430)[1] for y in(0,35,205)); f=np.concatenate([foto(m,y,esc=e)[0] for y in(0,35,205)],1); png(f'{sai}/{k}.png',np.concatenate([f,np.full(f.shape[:2]+(1,),255)],2))
f=foto(O['piglin'],35,230)[0]; png(f'{sai}/o.png',np.concatenate([f,np.full(f.shape[:2]+(1,),255)],2))
