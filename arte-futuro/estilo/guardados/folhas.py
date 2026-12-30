#!/usr/bin/env python3
"""Uso: folhas.py [pasta]. Faz creeper.png, enderman.png (parados: ficam para depois)"""
import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.dirname(os.path.abspath(__file__))+"/.."]
from creeper_enderman import *
sai=sys.argv[1] if len(sys.argv)>1 else AQUI+"/guardados"; E=7; V=((0,'frente'),(40,'3/4'),(90,'lado'),(205,'costas'))
cr=monta('creeper',creeper()); en=monta('enderman',enderman()); en_s=monta('enderman_s',enderman(False,False))
def prova(nome,orig,m,sil,alt,E,obs=''):
    a=[original(*orig,y,E) for y in(0,40)]
    salva(f'{sai}/{nome}.png',[([a[0],foto(m,0,E),foto(m,40,E)],['original','mutante: frente','mutante: 3/4'],alt),([foto(m,90,E),foto(m,205,E),preta(a[1]),preta(foto(sil,40,E))],['mutante: lado','mutante: costas','silhueta original','silhueta mutante'+obs],alt)])
prova('creeper',('creeper','creeper/creeper'),cr,cr,460,8); prova('enderman',('enderman','enderman/enderman'),en,en_s,760,7,' (sem os blocos)')
