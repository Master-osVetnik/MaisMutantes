"""Zumbi Mutante: A Arrombador, B Coveiro, C Comilão."""
from comum import *
CAB='p:zumbi:0,0,8,8,8'; CAM='p:zumbi:16,16,8,12,4'; BRA='p:zumbi:40,16,4,12,4'; PER='p:zumbi:0,16,4,12,4'
def porta(face,w,h,rng):
    """a porta de ferro do jogo, inteira, com as janelas abertas"""
    t=np.concatenate([pega('iron_door_top'),pega('iron_door_bottom')])[:32]
    if face in('frente','tras') and (w,h)==(16,32): a=t.copy(); a=a if face=='frente' else a[:,::-1]
    else: a=np.zeros((h,w,4)); a[...,:3]=t[20:21,1:2,:3]*.8; a[...,3]=255
    return a*np.array([gerar.LUZ[face]**.5]*3+[1])
DESENHO['porta']=porta
def a(pose='parado'):
    at=pose=='ataque'; Rt=gerar.rot((22,0,0) if at else (4,6,0))
    fe='n:iron_block~fer~luz.84'; k=lambda i:gerar.rot(i)
    def escudo(R):
        W=gerar.rot((8,0,0) if at else (3,10,0)); q=[C(-8,-16,-1.5,16,32,3,'porta'),C(-10,-18,-2,2,36,4,'n:iron_block~fer~luz.8'),C(8,-18,-2,2,36,4,'n:iron_block~fer~luz.8'),C(-8,-18,-2,16,2,4,'n:iron_block~fer~luz.8'),C(-8,16,-2,16,2,4,'n:iron_block~fer~luz.8')]
        return [P('porta',tuple(R.T@np.array([4,6,-3.])) if at else (0,4,0),rel(R,W),q)]
    elmo=P('elmo',(.5,-11.5,0),(-3,0,-12),[C(-8.5,-8,-8.5,17,8,17,fe),C(-6,-10,-6,12,2,12,fe),C(-9,-1,-9,9,7,18,fe)])
    cab=P('cabeca',(0,-20,-1),rel(Rt,gerar.rot((6 if at else 0,0,3))),[C(-7,-14,-7.5,14,14,14,CAB,*rosto('zumbi',14,14))],[elmo])
    bd=mao('braco_d',(-15,-16,0),Rt,(-.35,.75,.75) if at else (-.22,.93,-.32),8,23,8,BRA); bd['c']+=[C(-5,-5,-5,10,8,10,fe),C(-6,-6,-4,2,6,8,fe)]
    be=mao('braco_e',(15,-16,0),Rt,(-.12,.10,-1) if at else (.12,.50,-.85),8,21,8,BRA,filhos=escudo)
    corpo=P('corpo',(0,8,0),euler(Rt),[C(-11,-20,-6,22,20,12,CAM),C(-12,-21,-7,24,14,14,fe),C(-9,-8,-6.6,18,4,13,fe)],[cab,bd,be])
    rs=((-34,0,3),(26,0,-3)) if at else ((-6,8,2),(5,-8,-2))
    bota=C(-5,10,-5.5,10,7,11,fe)
    return dict(tam=(128,128),p=[corpo,perna('perna_d',-5.5,7,0,rs[0],8,17,8,PER),perna('perna_e',5.5,7,0,rs[1],8,17,8,PER,bota)])
def pa(n,p,r):
    f='n:iron_block~fer~luz.85'; m='b:spruce_planks'
    return P(n,p,r,[C(-1.5,-12,-1.5,3,46,3,m),C(-5,-14,-1.5,10,3,3,m),C(-2.5,29,-2.5,5,7,5,f),C(-8,35,-1.5,16,15,3,f),C(-6,50,-1.5,12,3,3,f),C(-3,53,-1.5,6,2,3,f)])
def lanterna(n,p,r):
    g=[(f,2,3,5,5,'#ffb347','brilho') for f in('frente','tras','dir','esq')]+[(f,3,4,3,3,'#fff0a8','brilho') for f in('frente','tras','dir','esq')]
    return P(n,p,r,[C(-4.5,5,-4.5,9,10,9,'s:anvil~luz1.15',*g),C(-3,3,-3,6,2,6,'s:anvil')],[corrente(n+'c',(0,0,0),(0,0,0),4)])
def b(pose='parado'):
    at=pose=='ataque'; Rt=gerar.rot((20,-14,0) if at else (6,0,0)); lama='~luz.92'
    if at: dD,sh=(.25,.35,-.95),(.35,.62,-.75)
    else: dD,sh=(-.02,.52,-.70),(-.10,-.60,.80)
    pega_=lambda R:[pa('pa',(0,0,0),rel(R,eixo(sh,(0,-.8,-.6) if not at else (0,-.6,-.8))))]
    cab=P('cabeca',(0,-24,-1),rel(Rt,gerar.rot((10 if at else 4,0,-5))),[C(-6,-13,-7,12,13,12,CAB,*rosto('zumbi',12,13))])
    bd=mao('braco_d',(-9.5,-21,0),Rt,dD,5,26,5,BRA,filhos=pega_)
    be=mao('braco_e',(9.5,-21,0),Rt,(-.55,.30,-.80) if at else (.16,.98,-.10),5,27,5,BRA)
    cinto=[C(-8,-3,-5,16,3,10,'s:dark_oak_planks'),C(-2,-3.5,-5.5,4,4,1,'n:iron_block~luz.8')]
    aba=[P('aba_f',(0,0,-4),(-4 if not at else -20,0,0),[C(-7.5,-1,-.5,15,13,1,'p:zumbi:16,16,8,12,4:2,9~barra4')]),P('aba_t',(0,0,4),(8,0,0),[C(-7.5,-1,-.5,15,17,1,'p:zumbi:16,16,8,12,4:2,9~barra5')])]
    corpo=P('corpo',(0,0,0),euler(Rt),[C(-7,-24,-4,14,24,8,'p:zumbi:16,16,8,12,4:2,10~topo'),*cinto],[cab,bd,be,lanterna('lanterna',(8.5,-2,-3),rel(Rt,gerar.rot((0,20,-8))))]+aba)
    rs=((-24,0,3),(22,0,-3)) if at else ((-3,8,2),(4,-8,-2))
    return dict(tam=(128,128),p=[corpo,perna('perna_d',-3.8,-1,0,rs[0],6,25,6,PER),perna('perna_e',3.8,-1,0,rs[1],6,25,6,PER)])
def c(pose='parado'):
    at=pose=='ataque'; Rt=gerar.rot((-10,0,0) if at else (-3,0,0)); ce='p:zumbi:16,16,8,12,4:2,9~topo'; pele='p:zumbi:40,16,4,12,4:4,12~topo'
    def coxa(R): return [P('coxa',(0,1,-1),rel(R,eixo((-.1,-.95,-.25) if not at else (0,-.6,-.8))),[C(-1.5,-5,-1.5,3,12,3,'b:bone_block_side'),C(-3,-7,-2,6,3,4,'b:bone_block_side'),C(-5,6,-4.5,10,11,9,'s:@cooked_chicken~calmo'),C(-3.5,17,-3,7,3,6,'s:@cooked_chicken~calmo'),C(-3.5,4,-3,7,2,6,'s:@cooked_chicken~calmo')])]
    cab=P('cabeca',(0,-21,-3),rel(Rt,gerar.rot((-8 if at else 3,0,-4))),[C(-7.5,-12,-7.5,15,13,14,CAB,*rosto('zumbi',15,13)),C(-9,-5,-6,18,6,10,pele)])
    if at: cab['c'][0]['e']+= [('frente',5,10,5,3,'#2a3a1c')]
    umb=[('frente',11,3,2,2,'#33501f')]
    pan=[C(-14,-21,-11,28,16,22,ce),C(-16,-17,-8,32,11,16,ce),C(-11,-17,-14,22,11,3,ce+'~barra2'),
         C(-13,-6,-10,26,6,20,pele),C(-12,-7,-13,24,7,4,pele,*umb),C(-15,-7,-8,30,5,16,pele),C(-13,-1,-10,26,5,20,'p:zumbi:0,16,4,12,4:0,4')]
    bd=mao('braco_d',(-16,-17,-2),Rt,(-.35,.12,-.9) if not at else (-.2,-.35,-.9),8,16,8,BRA,filhos=coxa); be=mao('braco_e',(16,-17,-2),Rt,(.55,.80,-.15) if not at else (.8,.1,-.6),8,16,8,BRA)
    corpo=P('corpo',(0,14,0),euler(Rt),pan,[cab,bd,be])
    rs=((-28,6,0),(14,-6,0)) if at else ((0,14,0),(0,-14,0))
    return dict(tam=(128,128),p=[corpo,perna('perna_d',-7,15,0,rs[0],10,9,10,'p:zumbi:0,16,4,12,4:5,12'),perna('perna_e',7,15,0,rs[1],10,9,10,'p:zumbi:0,16,4,12,4:5,12')])
