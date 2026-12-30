#!/usr/bin/env python3
"""Uso: folhas.py [pasta]. Faz golem-de-neve.png e folha-estilo.png"""
from golem_neve import *
import opcoes3
from opcoes import nev_ori
sai=sys.argv[1] if len(sys.argv)>1 else AQUI
def jogo(t,yaw,esc,S=1200): i,_=desenho.foto(t,yaw,esc=esc,L=S,pitch=10); return i,(abs(i-FUNDO).max(-1)>1)
g=monta('golem_neve',golem_neve()); o=nev_ori(); E=8
salva(f'{sai}/golem-de-neve.png',[([jogo(o,0,E),foto(g,0,E),foto(g,40,E)],['original','mutante: frente','mutante: 3/4'],560),([foto(g,90,E),foto(g,205,E),preta(jogo(o,40,E)),preta(foto(g,40,E))],['mutante: lado','mutante: costas','silhueta original','silhueta mutante'],560)])
v=monta('ovelha',M['ovelha']); E=6.4; f=opcoes3.N['ferro_d1'][0]()
salva(f'{sai}/folha-estilo.png',[([foto(v,y,E),foto(g,y,E),jogo(f,y,E)],l,600) for y,l in((35,['Ovelha (v1, aprovada)','Golem de Neve (prova)','Golem de Ferro D1 (aprovado)']),(205,['costas']*3))]+[([preta(foto(v,35,E)),preta(foto(g,35,E)),preta(jogo(f,35,E))],['silhueta']*3,600)])
