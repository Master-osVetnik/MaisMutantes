"""Afogado Mutante, versões simples: D Cabeleira de Algas, E Nadadeiras, F Inchado. Só o corpo muda; nada nas mãos."""
from comum import *
CAB='p:afogado:0,0,8,8,8'; CAM='p:afogado:16,16,8,12,4'; BRA='p:afogado:40,16,4,12,4'; PER='p:afogado:0,16,4,12,4'; PELE='p:afogado:40,16,4,12,4:6,12~topo'
def passos(pose): return {'parado':((-7,4,1.5),(8,-4,-1.5)),'nadando':((64,0,2),(92,0,-2)),'ataque':((-22,0,4),(20,0,-4))}[pose]
INC={'parado':(5,0,0),'nadando':(76,0,0),'ataque':(18,0,0)}
def _verdes():
    t=pega('afogado')[0:8,8:16,:3].reshape(-1,3); t=np.concatenate([t,pega('afogado')[8:12,24:32,:3].reshape(-1,3)]); g=t[(t[:,1]>t[:,2]+60)&(t[:,1]>t[:,0]+40)]; return g[np.argsort(g.sum(1))]
VERDES=_verdes()
def _alga(face,w,h,rng):
    """as algas do jogo, em fios que descem; pontas desiguais"""
    a=np.zeros((h,w,4)); n=len(VERDES)
    for x in range(w):
        b=rng.randrange(n)
        for y in range(h):
            if rng.random()<.22: b=rng.randrange(n)
            a[y,x]=(*VERDES[b]*(.80 if (x%4==0 and face not in('cima','baixo')) else 1),255)
        if face in('frente','tras','dir','esq') and h>8: a[h-rng.randrange(0,5) if h else 0:,x,3]=0 if rng.random()<.8 else 255
    if face=='baixo' and True: a[...,3]=0
    a[...,:3]=np.clip(a[...,:3]*gerar.LUZ[face]**.55,0,255); return a
DESENHO['alga']=_alga
def mecha(n,p,r,l,w,d=2,c=(6,6)):
    """mecha em três gomos, para balançar"""
    q=l//3; return P(n,p,r,[C(-w/2,0,-d/2,w,q+1,d,'alga')],[P(n+'b',(0,q,0),(c[0],0,0),[C(-w/2,0,-d/2,w,q+1,d,'alga')],[P(n+'c',(0,q,0),(c[1],0,0),[C(-w/2,0,-d/2,w,q+4,d,'alga')])])])
def d(pose='parado'):
    """as algas da cabeça cresceram e viraram uma cabeleira"""
    at=pose=='ataque'; na=pose=='nadando'; Rt=gerar.rot(INC[pose]); Rc=gerar.rot({'parado':(4,0,-3),'nadando':(28,0,0),'ataque':(6,0,-6)}[pose]); w=lambda e:rel(Rc,gerar.rot(e))
    ab=0 if not at else 26; cai=(lambda x,z:(80+x*.3,0,z)) if na else (lambda x,z:(x+ab,0,z)); cv=(5,6) if not na else (6,-10)
    ms=[mecha('alga_c1',(-4.5,-11,7.5),w(cai(11,3)),33,6,3,(-6,-3) if not na else cv),mecha('alga_c2',(.5,-12,8.2),w(cai(15,0)),39,6,3,(-8,-4) if not na else cv),mecha('alga_c3',(5,-11,7.5),w(cai(10,-3)),30,6,3,(-5,-3) if not na else cv),
        mecha('alga_d1',(-7.6,-11,3),w(cai(4,7)),24,3,7,(0,0)),mecha('alga_e1',(7.6,-11,3),w(cai(4,-7)),27,3,7,(0,0)),
        mecha('alga_d2',(-7.4,-11,-3),w(cai(0,4)),15,2,5,(0,0)),mecha('alga_e2',(7.4,-11,-3),w(cai(0,-4)),12,2,5,(0,0))]
    cab=P('cabeca',(0,-19,-1),rel(Rt,Rc),[C(-6.5,-13,-7,13,13,13,CAB,*rosto('afogado',13,13)),C(-7.5,-14.4,-7.6,15,4,15,'alga')],ms)
    def braco(l,s):
        dd={'parado':(.05*s,.30,-1),'nadando':(.25*s,.10 if s<0 else .5,-1),'ataque':(.12*s,-.45 if s<0 else .25,-1)}[pose]
        return mao('braco_'+l,(11.5*s,-16,0),Rt,dd,7,23,7,BRA,frente=(0,-1,0))
    corpo=P('corpo',(0,2,0),euler(Rt),[C(-8,-19.5,-4.5,16,21,9,CAM)],[cab,braco('d',-1),braco('e',1)])
    rs=passos(pose); return dict(tam=(256,128),p=[corpo,perna('perna_d',-4.2,2,0,rs[0],7,20,7,PER),perna('perna_e',4.2,2,0,rs[1],7,20,7,PER)])
def _memb(face,w,h,rng):
    """membrana entre os dedos: verde-azulada, quase lisa"""
    a=np.zeros((h,w,4)); a[...,3]=255; M=[cor(c) for c in('#2f7f86','#33868a','#2c787f')]
    for y in range(h):
        for x in range(w): a[y,x,:3]=M[0 if rng.random()<.6 else rng.randrange(3)]*gerar.LUZ[face]**.55
    return a
from comum import _mat
DESENHO['membrana']=_memb
def leque(n,p,r,l,dedos=4,abre=19,e=2):
    """mão ou pé que virou nadadeira: dedos compridos em leque, de ponta redonda, com membrana entre eles (cresce para +y)"""
    m=(dedos-1)/2; L=lambda i:l-abs(i-m)*1.3; fs=[]
    for i in range(dedos):
        k=int(round(L(i))); fs.append(P(f'{n}_d{i}',((i-m)*1.5,0,0),(0,0,-(i-m)*abre),[C(-1.5,-1,-e/2,3,k,e,PELE),C(-1,k-1,-e/2,2,1,e,PELE)]))
    mb=[]; t=np.tan(np.radians(m*abre))
    for y in range(1,int(l*.86),3): w=2*int(round(m*1.5+y*min(t,1.2)*.86)); mb.append(C(-w/2,y,-.5,w,3,1,'membrana'))
    return P(n,p,r,[C(-3,-2,-e/2-.5,6,4,e+1,PELE),*mb],fs)
def e(pose='parado'):
    """mãos e pés viraram nadadeiras"""
    at=pose=='ataque'; na=pose=='nadando'; Rt=gerar.rot(INC[pose])
    cab=P('cabeca',(0,-19,-1),rel(Rt,gerar.rot({'parado':(3,0,3),'nadando':(22,0,0),'ataque':(4,0,0)}[pose])),[C(-6.5,-13,-7,13,13,13,CAB,*rosto('afogado',13,13))])
    def braco(l,s):
        dd={'parado':(.42*s,.72,-.62),'nadando':(.75*s,.25,-.55) if s<0 else (.35*s,.2,-1),'ataque':(.35*s,-.75,-.60) if s<0 else (.45*s,.30,-.9)}[pose]
        # a palma vira para a frente (ou para baixo, nadando)
        return mao('braco_'+l,(11*s,-16,0),Rt,dd,6,18,6,BRA,frente=(0,0,-1) if not na else (0,1,0),filhos=lambda R:[leque('leque_'+l,(0,3.5,0),(-14,0,0) if not at else (-34,0,0),16)])
    corpo=P('corpo',(0,1,0),euler(Rt),[C(-8,-19.5,-4.5,16,21,9,CAM)],[cab,braco('d',-1),braco('e',1)])
    rs=passos(pose)
    def pe(n,s,r):
        q=perna(n,4.4*s,1,0,r,7,20,7,PER)
        # pé de pato: deitado no chão quando em pé, esticado para trás ao nadar
        R=gerar.rot(r); alvo=gerar.rot((-90,-14*s,0)) if not na else gerar.rot((r[0]+8,0,0)); q['f'].append(leque('pe_'+n,(0,18.8,-2),rel(R,alvo),14,3,20)); return q
    return dict(tam=(256,128),p=[corpo,pe('perna_d',-1,rs[0]),pe('perna_e',1,rs[1])])
def f(pose='parado'):
    """cheio de água: estufou por igual, e a roupa ficou apertada e abriu"""
    at=pose=='ataque'; na=pose=='nadando'; Rt=gerar.rot({'parado':(0,0,0),'nadando':(70,0,0),'ataque':(-12,0,0)}[pose]); T='p:afogado:16,16,8,12,4'
    cab=P('cabeca',(0,-25,-2),rel(Rt,gerar.rot({'parado':(3,0,-4),'nadando':(25,0,0),'ataque':(4,0,0)}[pose])),[C(-6,-11,-6.5,12,12,12,CAB,*rosto('afogado',12,12)),C(-8,-5,-5.5,16,6,10,PELE)])
    def braco(l,s):
        dd={'parado':(.62*s,.72,-.35),'nadando':(.8*s,.1 if s<0 else .5,-.6),'ataque':(.85*s,-.35,-.4)}[pose]
        q=mao('braco_'+l,(13*s,-19,0),Rt,dd,8,19,8,BRA); q['c'].append(C(-5,6,-5,10,9,10,PELE)); return q
    corpo=P('corpo',(0,8,0),euler(Rt),[C(-10,-26,-8,20,27,16,T),C(-13,-23,-9,26,21,18,T+':3,11~topo'),C(-11,-21,-12,22,17,24,T+':4,11~topo'),C(-14.5,-19,-6,29,13,12,T+':3,10~topo')],[cab,braco('d',-1),braco('e',1)])
    rs=passos(pose); p=lambda n,s,r:perna(n,5.6*s,7,0,r,9,15,9,PER,C(-5.5,0,-5.5,11,8,11,'p:afogado:0,16,4,12,4:0,6~topo'))
    return dict(tam=(256,128),p=[corpo,p('perna_d',-1,rs[0]),p('perna_e',1,rs[1])])
