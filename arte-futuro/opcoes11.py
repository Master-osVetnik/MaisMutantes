#!/usr/bin/env python3
"""Enderman C8 com o núcleo 3 (escolhido em 25/12/2026) e as quatro cabeças. Uso: opcoes11.py <pasta>"""
from desenho import *
import opcoes9
from opcoes10 import nucleo,nuvem,CY
L={'enderman_h1':'Cabeça 1: a mesma, bem maior','enderman_h2':'Cabeça 2: boca aberta com luz roxa','enderman_h3':'Cabeça 3: dividida, com pérola do End','enderman_h4':'Cabeça 4: coroa de olhos do End'}
def monta(k):
    t=opcoes9.N[k][0](); t['f']['n0']=pc(); return poe(t,nucleo((0,CY,0),11.5),nuvem(80,(0,CY,0),(10,10,9),7),nuvem(60,(0,CY,0),(18,24,14)))
if __name__=='__main__':
    sai=sys.argv[1]
    for k in L: linha(None,monta(k),k+'_n3',sai,vistas=(0,35,205))
    folha(sai,'opcoes11-enderman.png',[(f'{sai}/{k}_n3.png',L[k]) for k in L])
