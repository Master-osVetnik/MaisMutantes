"""Morcego, versões B (orelhas em concha larga, rasteiro) e C (orelhas compridas, em pé, asas como capa)."""
from morcego import *
def bicho(v,pose):
    B=v=='b'
    br,an,po,lm=(10,20,15,17) if B else (9,20,15,19)                                # braço, antebraço, ponta da asa, fundo da membrana
    G=dict(chao=(-8,0,0) if B else (-56,0,0),voo=(-42,0,0),pendurado=(90,180,0))[pose]; Rc=gerar.rot(G)
    Rcab=gerar.rot(dict(chao=(4,0,0) if B else (-2,0,0),voo=(-4,0,0),pendurado=(12,0,180))[pose])
    chao=[((.70,-.66,.10),(.1,.2,1)),((.26,.96,-.06),(.10,-.05,1)),((-.15,-.72,.70),(0,-.70,-.70))] if B else [((.80,.42,-.35),(.2,0,1)),((.10,.99,.02),(.45,0,.9)),((-.12,-.98,.12),(.35,.1,.93))]
    A=dict(chao=chao,voo=[((.86,-.50,.05),(0,.75,.66)),((.96,-.06,-.10),(0,.85,.5)),((.84,.50,.10),(-.4,.8,.45))],pendurado=[((-.95,-.05,.05),(0,-1,0)),((.12,-.98,-.22),(.75,0,-.66)),((-.10,.98,.10),(.88,0,-.48))])[pose]
    R1,R2,R3=[base3(x=x,z=z) for x,z in A]; fora=dict(chao=-3.5 if B else -3,voo=0,pendurado=3)[pose]
    mao=P('mao_e',(an,fora,0),rel(R2,R3),[C(0,-1,-1,po,2,2,'mo_dedo'),C(0,0,1,po,0,lm,'mo_asaC_L')])
    ante=P('antebraco_e',(br,0,0),rel(R1,R2),[C(-3,-3,-3,an+1,6,6,'mo_braco'),C(0,0,2,an,0,lm,'mo_asaB_L'),C(an-2,-4,-7,4,8,10,'mo_pelo2'),C(an-2,-1,-10,3,2,3,'mo_unha')],[mao])
    sx=8 if B else 6
    braco=P('braco_e',(sx,-3,-7),rel(Rc,R1),[C(-3,-3.5,-3.5,br+5,7,7,'mo_pelo2'),C(0,0,2,br,0,lm,'mo_asaA_L')],[ante])
    o=hexa(K['o']); ES=hexa(K['p0'])
    olho=lambda x,p,y:[('frente',x,y,3,3,o,'brilho'),('frente',p,y+1,1,2,ES)]
    if B:   # cabeça larga e baixa; focinho curto arrebitado; orelha em concha larga, com a lingueta de morcego na frente
        ore=P('orelha_e',(6,-4,1),(-6,-16,44),[C(-7,-6,-1.5,15,6,3,'mo_orelha'),C(-9,-15,-1.5,20,9,3,'mo_orelha'),C(-7,-19,-1.5,17,4,3,'mo_orelha'),C(-4,-22,-1.5,12,3,3,'mo_orelha'),C(-1,-25,-1.5,6,3,3,'mo_orelha'),C(-2,-11,-2.5,4,8,1,'mo_trago')])
        cx_=[C(-10,-7,-11,20,12,13,'mo_cab',*olho(1,3,4),*olho(16,16,4)),C(-3,-2,-13,6,5,2,'mo_focinho',('frente',2,0,2,2,ES)),C(-8,-9,-9,16,2,10,'mo_cab')]; pc_=(0,-2,-12); pp=(0,3,-18)
        tronco=[C(-10,-8,-12,20,15,14,'mo_pelo'),C(-8,-6,2,16,12,10,'mo_pelo'),C(-8,-10,-10,16,2,11,'mo_pelo')]; y=10
        perna=P('perna_e',(7,2,9),rel(Rc,gerar.rot(dict(chao=(-6,-28,0),voo=(35,0,-8),pendurado=(0,0,180))[pose])),[C(-3,-2,-3,6,9,6,'mo_pelo2')]+[C(-3+i*2.5,7,-6,1,2,6,'mo_unha') for i in range(3)])
    else:   # cabeça estreita, gola clara; orelhas compridas, abertas para os lados, com a ponta virada para cima
        ore=P('orelha_e',(5,-3,0),(-4,-14,72),[C(-6,-7,-1.5,12,7,3,'mo_orelha'),C(-7,-17,-1.5,14,10,3,'mo_orelha'),C(-2,-10,-2.5,4,7,1,'mo_trago')],[P('orelha2_e',(1,-16,0),(0,0,-34),[C(-7,-8,-1.5,13,9,3,'mo_orelha'),C(-5,-13,-1.5,9,5,3,'mo_orelha'),C(-3,-17,-1.5,5,4,3,'mo_orelha')])])
        cx_=[C(-7,-8,-9,14,13,12,'mo_cab',*olho(0,2,5),*olho(11,11,5)),C(-3,-1,-12,6,5,3,'mo_focinho',('frente',2,1,2,2,ES)),C(-5,-10,-7,10,2,9,'mo_cab')]; pc_=(0,-3,-12); pp=(0,2,-18)
        tronco=[C(-8,-7,-12,16,13,13,'mo_pelo'),C(-6,-5,1,12,10,11,'mo_pelo'),C(-9,-8,-13,18,15,5,'mo_gola')]; y=8
        perna=P('perna_e',(4,2,10),rel(Rc,gerar.rot(dict(chao=(0,-18,0),voo=(35,0,-8),pendurado=(0,0,180))[pose])),[C(-2.5,-2,-2.5,5,10,5,'mo_pelo2')]+[C(-2.5+i*2,8,-6,1,2,6,'mo_unha') for i in range(3)])
    cab=P('cabeca',pp if pose=='pendurado' else pc_,rel(Rc,Rcab),cx_,dois(ore))
    return dict(tam=(128,128),p=[P('corpo',(0,y,0),G,tronco,[cab]+dois(braco)+dois(perna))])
modelo_b=lambda pose='chao':bicho('b',pose)
modelo_c=lambda pose='chao':bicho('c',pose)
_m=PINTOR['mo']
def pinta_gola(mat,face,w,h,rng):
    if 'trago' in mat: return opaca((np.zeros((h,w,3))+(K['p5']*.62+cor('#b98a68')*.45)*.8)*ruido(rng,w,h,.03),gerar.LUZ[face]**.6)
    if 'gola' not in mat: return _m(mat,face,w,h,rng)
    m=np.zeros((h,w,3))+K['p5']; c=K['p5']*.62+cor('#b98a68')*.45                     # gola de pelo mais claro
    for x in range(w):
        y=rng.randrange(0,3)
        while y<h: l=rng.randrange(1,4); m[y:y+l,x]=c*.5+K['p5']*.5 if rng.random()<.6 else K['p4']; y+=l+rng.randrange(1,3)
    return opaca(m*ruido(rng,w,h,.03),gerar.LUZ[face]**.6*1.05)
PINTOR['mo']=pinta_gola
