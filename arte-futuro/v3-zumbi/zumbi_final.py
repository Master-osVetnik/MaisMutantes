#!/usr/bin/env python3
"""Zumbi Mutante escolhido: K, Meio Derretido, versão final (mesma forma, rosto, cores e poses).
Uso: source ambiente.sh; $PY zumbi_final.py. Refaz zumbi-meio-derretido-final.png e trio-final.png.
Sem ataque: o chicote foi recusado pelo usuário e o novo ainda será combinado."""
from comum import *
import zumbi_derretendo as ZD
from zumbi_derretendo import *
from zumbi_derretendo import _mat
def cabeca_lisa(nome,*r,**q):
    """as fatias aprovadas, mas o degrau que sobra à vista tem a mesma cor e luz dos vizinhos: some a listra"""
    cs=fatias(nome,*r,**q); n=len(cs); rg=random.Random(7); esq0=DESENHO[cs[-1]['m']]
    lado=esq0('esq',13,cs[-1]['t'][1],random.Random(1)); cabelo=lado[:5]
    def troca(i,velho):
        def g(face,w,h,rng):
            m=velho(face,w,h,rng)
            if face=='esq' and i<n-1:
                for y in range(h):
                    for x in range(w): m[y,x]=cabelo[rg.randrange(5),min(w-1,max(0,x+rg.randrange(-1,2)))]
            if face=='cima' and i:                 # topo do degrau: mesmo tom do lado
                for y in range(h):
                    for x in range(w): m[y,x,:3]=cabelo[rg.randrange(5),min(12,max(0,h-1-y)),:3]*.89
            return m
        return g
    for i,c in enumerate(cs): DESENHO[c['m']]=troca(i,DESENHO[c['m']])
    return cs
def k(pose='parado'):
    """metade inteira, metade derretida: do rosto ao pé, que arrasta numa poça"""
    at=False; Rt=gerar.rot({'parado':(4,0,6),'andando':(10,0,9),'andando2':(5,0,12)}[pose]); Rc=gerar.rot({'parado':(3,0,5),'andando':(4,0,8),'andando2':(4,0,9)}[pose])
    enf=[('frente',2,6,3,2,OLHO),('frente',9,5,4,2,OLHO),('esq',0,5,2,2,OLHO),('frente',8,3,4,2,SOMBRA),('frente',3,10,6,2,'#24351a')]
    cab=P('cabeca',(0,-19,-1),rel(Rt,Rc),cabeca_lisa('kc',CAB,13,13,13,enf,[(5,0,0),(2,1,0),(2,2,1),(2,3,2),(2,5,3)],(-6.5,-13,-7))+[C(0,1.5,-7.6,7,11,14,'pele1'),C(3.5,3,-7.8,4,12,13,'pele3'),C(4,-6,-3,4,16,10,'pele3')],
        [fio('q1',(2.2,3,-7),Rc,14,3),fio('q2',(5.6,5,-6.5),Rc,8,2),fio('q3',(6.5,3,0),Rc,14,3),fio('q4',(6.8,4,4.5),Rc,8,2)])
    bd=mao('braco_d',(-11.3,-16,0),Rt,{'parado':(-.03,.05,-1),'andando':(-.03,-.06,-1),'andando2':(-.03,.06,-1)}[pose],7,23,7,BRA,frente=(0,-1,0))
    # o braço derretido escorregou do ombro e pende até perto do chão; no ataque vira chicote mole
    d1,d2={'parado':((.22,1,-.30),(.03,1,-.12)),'andando':((.22,1,-.1),(.05,1,.22)),'andando2':((.22,1,-.35),(.05,1,-.25))}[pose]; fr=(0,-1,0) if at else (0,0,-1); R1,R2=eixo(d1,fr),eixo(d2,fr); mole=None
    dedos=[fio(f'de{i}',(x,10,z),R2,L,w,'pele',(0,1,0) if not at else (mole[0]+x*.10,mole[1]+z*.06,mole[2])) for i,(x,z,L,w) in enumerate(((-1.6,-1,8 if not at else 20,3),(1.5,.6,5 if not at else 14,3),(0,1.6,3 if not at else 6,2)))]
    extra=[cortina('ck1',(0,3,0),R1,6,12,9,'pele1')] if at else [fio('fk1',(3,5,0),R1,8,2,'camisa')]
    ex2=[cortina('ck2',(0,0,0),R2,5,9,10,'pele1')] if at else []
    be=P('braco_e',(11.5,-10.5,0),rel(Rt,R1),[C(-3.5,-4,-3.5,7,14,7,PELE),C(-4,-5,-4,8,12,8,'camisa3'),C(-3.8,1,-3.8,8,13,8,'pele3')],[P('ante_e',(0,9,0),rel(R1,R2),[C(-2.5,-1,-2.5,5,12,5,'pele_esc0'),C(-3,-1,-3,6,13,6,'pele3')],dedos+ex2),*extra])
    tr=fatias('kt',CAMISA,16,19,9,[],[(7,0,0),(2,1,0),(2,2,1),(2,4,1),(3,6,2)],(-8,-19.5,-4.5))
    corpo=P('corpo',(0,2,0),euler(Rt),[C(-7.5,-18,-4,15,20,8,'fundo'),*tr,C(-1,-14,-5.2,10,24,11,'camisa3f'),C(-8,-2,-4.5,9,5,9,'p:zumbi:0,16,4,12,4:0,3~topo'),C(0,0,-4.9,9,11,10,'calca1')],[cab,bd,be,fio('fc1',(8.5,-1,-3),Rt,13,3,'camisa'),fio('fc2',(6,2,4.5),Rt,9,2,'camisa')])
    rs={'parado':(-4,4,2),'andando':(-26,0,1),'andando2':(16,0,1)}[pose]; px,pz={'parado':(8,3),'andando':(8.5,13),'andando2':(8.5,3)}[pose]
    # perna derretida: afina no joelho, engrossa no pé e se espalha; o sapato afunda
    jo=np.array([5.5,13.,pz*.30-1]); qu=np.array([4.8,3.,0]); pe=np.array([px,20.5,pz]); A=eixo(jo-qu,(0,0,-1)); B=eixo(pe-jo,(0,0,-1))
    pm=[P('melt_coxa',tuple(qu),euler(A),[C(-3.5,-1,-3.5,7,12,7,'calca_esc0'),C(-4,0,-4,8,15,8,'calca6')]),P('melt_canela',tuple(jo),euler(B),[C(-2.5,-2,-2.5,5,10,5,'calca_esc0'),C(-3.2,-1,-3.2,6,9,6,'calca3')]),
        P('poca_pe',(px,0,pz),(0,0,0),[C(-11,23,-9,22,1,20,'poca_calca'),C(-5,21,-5,10,3,9,'calca_esc3'),C(-3.8,18,-3.8,8,5,7,'calca_esc3'),C(-3.5,19.5,-9,7,3,6,PE)]),P('poca_v',(px+4,-.1,pz-7),(0,0,0),[C(-5,23,-4,10,1,8,'poca_pele')])]
    return dict(tam=(256,256),p=[corpo,perna('perna_d',-4.3,2,0,rs,7,20,7,PER),*pm])
# peças que quase não se veem de lado nenhum (medido tirando uma por uma): saem para facilitar a animação
ESCONDIDAS={(n,i) for n,q in dict(q4=3,fk1=3,q3=4,de2=3).items() for i in range(q)}|{('q2',0),('melt_coxa',0)}
def montado(pose='parado',limpa=True):
    m=k(pose); r=pronto2('derretendo_k',m)
    if limpa:
        def tira(ps):
            for p in ps: p['c']=[c for i,c in enumerate(p['c']) if (p['n'],i) not in ESCONDIDAS]; tira(p['f'])
        tira(m['p'])
    return r
if __name__=='__main__':
    import deserto, afogado_inchado as AI
    assert os.path.basename(AQUI)=='v3-zumbi',AQUI
    F=lambda m,y,E:foto(m,y,E,1700); L_=lambda ims,ls:(ims,ls,int(max(np.ptp(np.where(q)[0]) for _,q in ims))+82)
    def comum_(y,E): i,_=desenho.foto(desenho.m('zombie','zombie/zombie'),y,esc=E,L=1700,pitch=10); return i,(abs(i-FUNDO).max(-1)>1)
    velha=pronto2('derretendo_k',ZD.k()); nova=montado(); vs=((0,'frente'),(35,'3/4'),(90,'lado'),(205,'costas'))
    for y,t in vs:
        (a,ka),(b,kb)=F(velha,y,7),F(nova,y,7); print(t,'cor mudou em',round(float((abs(a-b).max(-1)>45).sum()/ka.sum()),3),'silhueta em',round(float((ka!=kb).sum()/ka.sum()),4))
    a,b=medidas(nova[0]); print('peças',conta(velha[0]),'->',conta(nova[0]),'blocos',np.round((b-a)/16,1))
    salva(AQUI+'/zumbi-meio-derretido-final.png',[L_([comum_(y,7),F(velha,y,7),F(nova,y,7)],['comum','K anterior: '+t,'K final: '+t]) for y,t in vs])
    mu=pronto('deserto_a',deserto.a()); x=[comum_(35,7),F(nova,35,7),F(AI.BASE,35,7),F(mu,35,7)]; n=['comum','Zumbi Meio Derretido','Afogado Inchado','Múmia']
    salva(AQUI+'/trio-final.png',[L_(x,n),L_([F(m,0,7) for m in(nova,AI.BASE,mu)],['frente']*3),L_([preta(q) for q in x],n)])
