#!/usr/bin/env python3
"""Desenha as poses gravadas pelo teste: andando, avisando, poder (começo e meio), golpe. Uso: poses.py <pasta>"""
import sys,json,math,os
import numpy as np
import gerar
from gerar import M,monta,foto,png,AQUI
P=json.load(open(AQUI+'/../build/poses.json')); fil=[]
def aplica(ps,q):
    for p in ps:
        v=q[p['n']]; p['p']=tuple(v[:3]); p['r']=tuple(math.degrees(a) for a in v[3:6])
        if v[6]!=1: p['c']=[dict(c,p=tuple(a*v[6] for a in c['p']),t=c['t']) for c in p['c']]
        aplica(p['f'],q)
for n,m in M.items():
    T,B=monta(n,m); f=[]
    for q in P[n]: aplica(m['p'],q); f.append(foto(m,T,B,50,240,3.4))
    fil.append(np.concatenate(f,1))
for i in range(0,14,5):
    a=np.concatenate(fil[i:i+5],0); png(f'{sys.argv[1]}/poses{i//5}.png',np.concatenate([a,np.full(a.shape[:2]+(1,),255)],2))
