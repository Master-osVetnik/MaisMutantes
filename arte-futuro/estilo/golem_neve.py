"""Golem de Neve Mutante, do zero: a neve se acumulou nele. Mesma abóbora do jogo, no tamanho de um bloco."""
from base import *
from modelos import espelha
NEVE['nv']=('#f0fbff','#dcedf5','#a4c6da','#fafeff'); CARVAO='#26262b'; CARVAO_L='#55555c'; DOBRA='#a3c0d0'
def monte(x,y,z,l,a,p,q=2,t=2,en=()):
    """monte de neve: caixa grande com uma camada menor em cima, como a lã da ovelha da v1"""
    return [C(x-l/2,y,z-p/2,l,a,p,'nv',*en),C(x-l/2+q,y-t,z-p/2+q,l-2*q,t,p-2*q,'nv')]
def botao(x,y): return [('frente',x,y,3,3,CARVAO),('frente',x,y,2,1,CARVAO_L)]
def golem_neve():
    perna=P('perna_e',(5.5,8,1),(0,-8,-2),[C(-4,1,-4,8,11,8,'nv')],[P('pe_e',(0,12,0),(0,0,2),[C(-5,0,-7,10,4,12,'nv')])])
    dedos=[(f,x,y,1,a,DOBRA) for x in(4,9) for f,y,a in(('frente',8,6),('baixo',0,5))]
    def braco(n,rx,rz,cot): return P('braco_'+n,(15,-15,0),(rx,0,rz),[*monte(3,-4,0,14,12,14,2,3),C(-1,7,-4,8,8,8,'nv')],[P('antebraco_'+n,(3,14,0),(cot,0,-rz*.7),[C(-7,-1,-8,14,14,15,'nv',*dedos),C(-5,-3,-5,10,2,10,'nv')])])
    peito=P('peito',(0,-1,0),(10,0,0),[*monte(0,-18,0,26,18,17,3,4,en=[*botao(11,6),*botao(11,12)])],
        [P('cabeca',(0,-18,-5),(-7,0,0),[C(-8,-14,-9,16,16,16,'abobora')]),braco('e',-16,-12,-24),espelha(braco('e',12,-12,-30))])
    peito['f'][2]['f'][0]['n']='antebraco_d'
    return dict(tam=(128,128),p=[P('barriga',(0,-2,0),(0,0,0),[C(-9,0,-6,18,11,14,'nv',*botao(7,4))]),peito]+par(perna))
