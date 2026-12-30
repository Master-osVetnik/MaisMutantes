#!/usr/bin/env python3
"""Uso: source ambiente.sh; $PY folhas.py [pasta]. Refaz todas as imagens desta pasta."""
from comum import *
import axolote, morcego
sai=sys.argv[1] if len(sys.argv)>1 else AQUI
def com(nome,tx,yaw,E,s=1): i,_=desenho.foto(desenho.m(nome,tx,s),yaw,esc=E,L=1400,pitch=10); return i,(abs(i-FUNDO).max(-1)>1)
f=lambda m,y,E,p=10: foto(m,y,E,1400,p)
TX=axolote.usa('rosa'); ax=pronto('axolote_mutante',axolote.modelo()); mo=pronto('morcego_mutante',morcego.modelo())
voo=pronto('morcego_mutante',morcego.modelo('voo'))
q=morcego.modelo('pendurado'); monta('t',q); morcego.TETO=round(medidas(q)[0][1])-2; pen=monta('morcego_mutante',morcego.com_teto(morcego.modelo('pendurado')))
for n,m in(('axolote',ax),('morcego',mo),('morcego voando',voo)): a,b=medidas(m[0]); print(n,'caixas',conta(m[0]),'blocos (largura, altura, comprimento)',np.round((b-a)/16,2))
def folha(arq,orig,m,E,alt): salva(f'{sai}/{arq}',[([orig(35),f(m,0,E),f(m,35,E)],['comum','mutante: frente','mutante: 3/4'],alt),([f(m,90,E),f(m,205,E)],['mutante: lado','mutante: costas'],alt)])
oa=lambda y,E=9:com('axolotl',TX,y,E); ob=lambda y,E=9:com('bat','bat',y,E,.35)
folha('axolote.png',oa,ax,9,480); folha('morcego.png',ob,mo,9,610)
salva(f'{sai}/silhuetas.png',[([preta(oa(35,8)),preta(f(ax,0,8)),preta(f(ax,35,8)),preta(f(ax,205,8))],['comum','frente','3/4','costas'],420),([preta(ob(35,8)),preta(f(mo,0,8)),preta(f(mo,35,8)),preta(f(mo,205,8))],['comum','frente','3/4','costas'],540)])
salva(f'{sai}/morcego-poses.png',[([f(voo,0,7),f(voo,35,7)],['voando: frente','voando: 3/4'],540),([f(pen,0,7),f(pen,30,7),f(mo,35,7)],['pendurado: frente','pendurado: 3/4','no chão'],650)])
c=[]
for n in('rosa','marrom','dourado','ciano','azul'): axolote.usa(n); c.append(f(pronto('axolote_mutante',axolote.modelo()),30,5))
salva(f'{sai}/axolote-cores.png',[(c,['rosa','marrom','dourado','ciano','azul'],280)])
v=[monta(n,M[n]) for n in('ovelha','coelho')]
salva(f'{sai}/ao-lado-dos-aprovados.png',[([f(v[0],35,6),f(ax,35,6),f(mo,35,6),f(v[1],35,6)],['Ovelha (v1)','Axolote','Morcego','Coelho (v1)'],440)])
