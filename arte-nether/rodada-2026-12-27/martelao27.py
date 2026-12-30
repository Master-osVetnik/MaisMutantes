"""Versão B do Piglin Bárbaro: martelão de duas mãos (27/12/2026). As mãos são calculadas para encostar no cabo em qualquer pose."""
from base27 import *
import modelos27 as M, machadoes27 as H
from machadoes27 import OURO,COURO,PRESA,CABO,tom
def martelao(n,cabeca_,punhos,icone=True):
    """n: tamanho da figura; cabeca_: altura do meio da cabeça no cabo; punhos: trechos com couro. O ícone usa cabo curto; a peça em 3D, cabo longo"""
    y_,x_=np.mgrid[0:n,0:n]; U=((x_+.5)+(n-.5-y_))/2**.5; W=((n-.5-y_)-(x_+.5))/2**.5; c=cabeca_; bs=TX['gilded_blackstone']; r=abs(U-c)
    a=np.zeros((n,n,4)); g=np.zeros((n,n)); m=np.full((n,n),'',object); PAL=dict(ouro=OURO,couro=COURO,presa=PRESA,cabo=CABO)
    pedra=(W>-4.6)&(W<9.6)&(r<6.6); face=(W>=6.6)&(W<10.6)&(r<7.2)&~((W>9)&(abs(U-c+2.6)<1.05)); peso=(W<=-4.2)&(W>-9)&(r<4.8)
    L=[('cabo',(abs(W)<1.5)&(U>2.5)&(U<c+9.4),2.4,np.where(W>.3,0,np.where(W<-.6,2,1)))]+[('couro',(abs(W)<2)&(U>p)&(U<q),3.4,np.where(U.astype(int)%3==0,3,np.where(W>0,0,1))) for p,q in punhos]
    L+=[('ouro',(abs(W)<2.4)&(U>1.7)&(U<4.9),4.4,np.where(W>0,1,3)),('pedra',pedra,9,0),('ouro',peso,7,np.where(U>c+1,1,np.where(U>c-2,2,3))),('ouro',face,10,np.clip((10.6-W)/1.1,0,3)),
        ('couro',(W>-5.2)&(W<6)&(abs(r-4)<1.15),10.4,np.where(W>0,0,1)),('ouro',(abs(W-1)<1.2)&(r<1.2),10,1)]
    for mat,mk,gr,tm in L:
        for y,x in zip(*np.where(mk)): a[y,x]=bs[y%16,x%16]*[1.15,1.15,1.15,1] if mat=='pedra' else tom(PAL[mat],tm[y,x] if isinstance(tm,np.ndarray) else tm); g[y,x]=gr; m[y,x]=mat
    v=np.pad(a[...,3]>0,1); b=(a[...,3]>0)&~(v[:-2,1:-1]&v[2:,1:-1]&v[1:-1,:-2]&v[1:-1,2:]); esc=dict(ouro='#75370f',pedra='#15101a',couro='#38190d',cabo='#281e0b')
    for y,x in zip(*np.where(b)): a[y,x]=cor(esc[m[y,x]]) if icone else a[y,x]*[.8,.76,.72,1]   # em 3D a beirada só escurece: a face que bate continua de ouro
    a[...,:3]=np.clip(a[...,:3],0,255); return a,g
ICONE=martelao(32,30,((6,14),)); LONGO=martelao(39,38,((6,14),(17,27)),False); PX=1.45
def peca(ag,u0):   # origem no cabo, na altura u0; cabo = (0,-1,-1), face de ouro = (0,1,-1)
    a,g=ag; n=len(a); a,g=a[::-1,::-1].transpose(1,0,2),g[::-1,::-1].T; cz=u0/2**.5; cy=n-u0/2**.5; G=np.pad(np.where(a[...,3]>100,g,0),1); c=[]
    viz=dict(cima=(-1,0),baixo=(1,0),frente=(0,1),tras=(0,-1))
    for y in range(n):
        for x in range(n):
            if a[y,x,3]>100: c.append(dict(p=(-g[y,x]/2,y-cy,-(x+1-cz)),t=(g[y,x],1,1),fs={f:a[y:y+1,x:x+1] for f in FC if f not in viz or G[y+1+viz[f][0],x+1+viz[f][1]]<g[y,x]},luz=False))
    return c
def uni(v): v=np.array(v,float); return v/np.linalg.norm(v)
def braco_para(S,h,alvo):
    """giro do braço (matriz, sem torcer) que aponta o meio da mão h, a partir do ombro S, para o alvo"""
    S,h=np.array(S,float),np.array(h,float); T=uni(np.array(alvo,float)-S); A=rot((-90,0,0)); a=A@uni(h); v=np.cross(a,T); X=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); R=(np.eye(3)+X+X@X/(1+a@T))@A
    return R,S+R@h
def base(d,face):
    d=uni(d); face=np.array(face,float); face=uni(face-(face@d)*d); a0,b0=uni((0,-1,-1)),uni((0,1,-1)); return np.stack([d,face,np.cross(d,face)],1)@np.stack([a0,b0,np.cross(a0,b0)],1).T
def barbaro_b(corpo,cab,olha,md,me,face,diz=False):
    """md e me: para onde vão a mão direita (perto do pé do cabo) e a esquerda, em coordenadas do mundo. O cabo passa pelo meio das duas mãos"""
    b=M.barbaro(corpo=corpo,cab=cab); c=b[0]; c['p']=(c['p'][0],c['p'][1],c['p'][2]-5*max(0,1-corpo[0]/21)); R=rot(c['r']); t=np.array(c['p'],float); loc=lambda q:R.T@(np.array(q,float)-t)
    r=[braco_para((16*l,5,0),(2.5*l,20,0),loc(q)) for l,q in((-1,md),(1,me))]; vao=np.linalg.norm(r[1][1]-r[0][1]); p=P('mao',tuple(r[0][1]),base(r[1][1]-r[0][1],R.T@np.array(face,float)),peca(LONGO,9)); p['s']=PX
    c['f'][0]['r']=R.T@rot(olha)     # a cabeça olha para onde a pose manda, mesmo com o tronco virado
    for x in c['f']:
        if x['n'] in('b-1','b1'): v=r[0 if x['n']=='b-1' else 1][0]; x['r']=v; x['f']=[]
    c['f'].append(p)
    if diz: d=uni(R@(r[1][1]-r[0][1])); print('vão das mãos',round(vao,1),'mão esquerda na altura',round(9+vao/PX,1),'cabeça em',np.round(t+R@r[0][1]+d*(38-9)*PX).tolist(),[np.round(t+R@x[1]).tolist() for x in r])
    return b
REP=dict(corpo=(21,0,0),cab=(0,5,-8),olha=(-1,0,0),md=(-8,-2,-14),me=(8,8,-10),face=(0,0,-1))
def _p(**k): return {**REP,**k}
GOLPE_B=[('Parado',6,REP),('Balança para o lado',4,_p(corpo=(14,-42,0),olha=(-2,-6,0),md=(9,-5,-16),me=(26,-15,-2),face=(0,-.2,-1))),('Ergue com as duas mãos',4,_p(corpo=(9,-10,0),cab=(0,4,-8),olha=(-4,0,0),md=(-7,-40,-2),me=(7,-44,8),face=(0,-.5,-1))),('Segura',3,_p(corpo=(7,-12,0),cab=(0,4,-8),olha=(-6,0,0),md=(-7,-40,0),me=(7,-44,10),face=(0,-.4,-1))),
    ('Desce',2,_p(corpo=(28,22,0),olha=(6,0,0),md=(-12,-24,-24),me=(2,-24,-38),face=(0,.6,-1))),('Pancada no chão',7,_p(corpo=(40,38,0),olha=(12,4,0),md=(-4,-1,-14),me=(3,7,-30),face=(0,1,-.4)))]
def jogador_b():
    s='steve'; e=.72; S=lambda l:(5*l,2,0); r=[braco_para(S(l),(l,8.5,0),q) for l,q in((-1,(-4,14,-6)),(1,(4,8,-8)))]; p=P('mao',tuple(r[0][1]),base(r[1][1]-r[0][1],(0,-.3,-1)),peca(LONGO,9)); p['s']=e
    return [P('c',(0,0,0),(0,0,0),[B(s,(0,0),-4,-8,-4,8,8,8),B(s,(16,16),-4,0,-2,8,12,4)],[P('bd',S(-1),r[0][0],[B(s,(40,16),-3,-2,-2,4,12,4)]),P('be',S(1),r[1][0],[B(s,(32,48),-1,-2,-2,4,12,4)]),p]),P('pd',(-1.9,12,0),(6,0,0),[B(s,(0,16),-2,0,-2,4,12,4)]),P('pe',(1.9,12,0),(-6,0,0),[B(s,(16,48),-2,0,-2,4,12,4)])]
