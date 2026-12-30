#!/usr/bin/env python3
"""Uso: VENV=<venv com numpy>; source ambiente.sh; $PY folhas_f.py. Refaz as imagens das mãos do F."""
import copy
from comum import *
import golem_f as G
from opcoes3 import N as N3
MELHOR=1
f=lambda m,y,E,p=10:foto(m,y,E,2000,pitch=p)
def antigo(t,y,E): i,_=desenho.foto(t,y,esc=E,L=1700,pitch=10); return i,(abs(i-FUNDO).max(-1)>1)
COM=desenho.m('iron_golem','iron_golem/iron_golem'); JOG=desenho.m('player','player/wide/steve',.9375)
F0=G.F0; PO=('parado','andando','erguido','batendo')
A={(q,p):pronto(f'ferro_f{q}',G.golem_f(q,p)) for q in(1,2,3) for p in PO}
for k,m in A.items(): a,b=medidas(m[0]); print(k,conta(m[0]),np.round((b-a)/16,2),'mais baixo',round(b[1],1))
def linha(ims,ls,extra=95): return ims,ls,int(max(np.ptp(np.where(k)[0]) for _,k in ims))+extra
NO=('F1, Nós dos Dedos','F2, Coluna','F3, Mão Aberta')
def maos(m):
    """só antebraços e mãos: tira as caixas do resto"""
    m=copy.deepcopy(m)
    def r(ps):
        for p in ps:
            if not p['n'].startswith(('punho','ante')): p['c']=[]
            r(p['f'])
    r(m[0]['p'])
    def lado(ps): 
        for p in ps: p['f']=[q for q in p['f'] if not q['n'].endswith('_e') or not q['n'].startswith('braco')]; lado(p['f'])
    lado(m[0]['p']); return m
E=6
if __name__=='__main__':
    salva(AQUI+'/golem-F-maos.png',[linha([antigo(JOG,y,E),antigo(COM,y,E),f(F0,y,E)]+[f(A[q,'parado'],y,E) for q in(1,2,3)],['jogador','comum','F de antes','F1','F2','F3'] if y==0 else ['','','F'+l,'F1','F2','F3']) for y,l in((0,''),(35,''),(90,' de lado'),(205,' de costas'))])
    H=[maos(F0)]+[maos(A[q,'parado']) for q in(1,2,3)]; U=[maos(A[q,'erguido']) for q in(1,2,3)]
    salva(AQUI+'/golem-F-maos-de-perto.png',[linha([f(h,y,14,p) for h in H],l) for y,p,l in((0,10,['F de antes','F1','F2','F3']),(-40,22,['por dentro','','','']),(50,14,['por fora','','','']))])
    salva(AQUI+'/golem-F-poses.png',[linha([f(A[q,p],35,E) for q in(1,2,3)],[NO[q-1] if p=='parado' else f'F{q} '+dict(andando='andando',erguido='braços erguidos',batendo='batendo')[p] for q in(1,2,3)]) for p in PO])
    g=pronto('ferro_fg',G.golem_f(MELHOR,'parado',1.25)); a,b=medidas(g[0]); print('grande',np.round((b-a)/16,2)); D1=N3['ferro_d1'][0]()
    salva(AQUI+'/golem-F-tamanho.png',[linha([antigo(JOG,y,5),antigo(D1,y,5),f(A[MELHOR,'parado'],y,5),f(g,y,5)],['jogador','D1, 4,8',f'F{MELHOR}, 3,2',f'F{MELHOR}, 4'] if y==0 else ['']*4) for y in(0,35)],letra=28)
