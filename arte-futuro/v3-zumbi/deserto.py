"""Zumbi do Deserto Mutante: A Múmia, B Guardião do templo, C Andarilho."""
from comum import *
CAB='p:deserto:0,0,8,8,8'; CAM='p:deserto:16,16,8,12,4'; BRA='p:deserto:40,16,4,12,4'; PER='p:deserto:0,16,4,12,4'; FX='x:faixa'
def tira(n,p,R,l,larg=4,curva=(18,14)):
    """faixa solta: três pedaços de pano que se curvam"""
    q=l//3; return P(n,p,R,[C(-larg/2,0,0,larg,q+1,0,'x:faixa')],[P(n+'b',(0,q,0),(curva[0],0,0),[C(-larg/2,0,0,larg,q+1,0,'x:faixa')],[P(n+'c',(0,q,0),(curva[1],0,0),[C(-larg/2,0,0,larg,q+3,0,'tira:faixa')])])])
def a(pose='parado'):
    at=pose=='ataque'; Rt=gerar.rot((14,-10,0) if at else (5,0,0)); w=lambda e:rel(Rt,gerar.rot(e))
    cab=P('cabeca',(0,-21,-1),rel(Rt,gerar.rot((4,0,6))),[C(-6.5,-13,-7,13,13,13,CAB,*rosto('deserto',13,13)),C(-7,-13.5,-7.5,14,5,14,FX),C(-7,-4,-7.5,14,4,14,FX),C(-7,-9,-3,14,6,10,FX)],
        [tira('fita_cab',(3,-9,7.2),rel(gerar.rot((4,0,6)),gerar.rot((-18,0,-8))),24,5,(-10,16))])
    # braços de múmia, para a frente; as pontas das faixas pendem das mãos e arrastam no chão
    def fitas(l,cv,e): return lambda R:[tira('fita_m%s1'%l,(-1.5,2,0),rel(R,gerar.rot(e)),30,4,cv),tira('fita_m%s2'%l,(2,1,1.5),rel(R,gerar.rot((e[0]+8,20,0))),20,3,cv)]
    bd=mao('braco_d',(-11,-18,0),Rt,(-.25,-.75,-.6) if at else (.02,.30,-1),6,24,6,BRA,filhos=fitas('d',(26,30) if not at else (-30,-34),(-6,10,0) if not at else (110,0,0)))
    be=mao('braco_e',(11,-18,0),Rt,(.10,.10,-1) if at else (-.02,.14,-1),6,24,6,BRA,filhos=fitas('e',(26,30) if not at else (-14,-16),(-6,-10,0) if not at else (-78,0,0)))
    for q in(bd,be): q['c']+=[C(-3.5,-3.5,-3.5,7,11,7,FX),C(-3.5,10,-3.5,7,9,7,FX)]
    if at:                                             # no ataque as faixas viram chicote: uma vai para a frente, a outra vem de trás
        chic=lambda n,d,l,cv: lambda R:[tira(n,(0,2,0),rel(R,eixo(d,(1,0,0))),l,5,cv)]
        be=mao('braco_e',(11,-18,0),Rt,(-.15,-.05,-1),6,24,6,BRA,filhos=chic('fita_me1',(-.35,-.25,-.9),42,(-16,-22))); bd=mao('braco_d',(-11,-18,0),Rt,(-.35,-.75,-.4),6,24,6,BRA,filhos=chic('fita_md1',(-.4,-.6,.5),36,(34,40)))
        for q in(bd,be): q['c']+=[C(-3.5,-3.5,-3.5,7,11,7,FX),C(-3.5,10,-3.5,7,9,7,FX)]
    corpo=P('corpo',(0,3,0),euler(Rt),[C(-8,-21,-4.5,16,22,9,CAM),C(-8.5,-21.5,-5,17,12,10,FX),C(-8.5,-7,-5,17,9,10,FX)],[cab,bd,be,tira('fita_q',(6,1,5.2),w((-14,0,-6)),18,5,(-8,-10))])
    rs=((-26,0,3),(24,0,-3)) if at else ((-6,6,2),(9,-6,-2))
    pd=perna('perna_d',-4.3,3,0,rs[0],7,21,7,PER,C(-4,8,-4,8,14,8,FX)); pe=perna('perna_e',4.3,3,0,rs[1],7,21,7,PER,C(-4,3,-4,8,8,8,FX))
    return dict(tam=(128,128),p=[corpo,pd,pe])
def _templo(face,w,h,rng):
    """o desenho do Templo do Deserto (losango laranja com o centro azul) no arenito cortado"""
    a=pega('cut_sandstone')[np.arange(h)%16][:,np.arange(w)%16].copy()
    if face in('frente','tras'):
        la,az=pega('orange_terracotta'),pega('blue_terracotta')
        for y in range(h):
            for x in range(w):
                d=abs(x+.5-w/2)+abs(y+.5-h/2)
                if 4<d<=7: a[y,x]=la[y%16,x%16]*[1.15,1.15,1.15,1]
                elif d<=2.2: a[y,x]=np.append(az[y%16,x%16,:3]*[.75,1.0,1.9],255)
    a[...,:3]=np.clip(a[...,:3]*gerar.LUZ[face]**.55,0,255); return a
DESENHO['templo']=_templo
def coluna(n,p,r):
    s='b:cut_sandstone'; k='n:sandstone_top~luz.93'; f='s:orange_terracotta~luz1.15'
    return P(n,p,r,[C(-3,-14,-3,6,30,6,s),C(-4,-17,-4,8,3,8,k),C(-5.5,14,-5.5,11,3,11,k),C(-8,17,-8,16,16,16,'b:chiseled_sandstone'),C(-6.5,33,-6.5,13,3,13,k)])
def b(pose='parado'):
    at=pose=='ataque'; Rt=gerar.rot((18,20,0) if at else (5,0,0)); ar='b:cut_sandstone'; ci='b:chiseled_sandstone'; bo='n:sandstone_top~luz.9'
    cab=P('cabeca',(0,-22,-1),rel(Rt,gerar.rot((4,0,0))),[C(-7,-14,-8,14,14,14,CAB,*rosto('deserto',14,14)),C(-8.5,-16,-9,17,5,16,ar),C(-8.5,-11,-3,3,12,8,ar),C(5.5,-11,-3,3,12,8,ar),C(-5.5,-19,-6,11,3,10,bo),C(-2,-16,-9.6,4,4,1,'s:lapis_block~calmo')])
    W=eixo((-.25,-.70,-.65),(0,-.6,.7)) if at else eixo((-.08,-1,.05),(0,0,-1))
    bd=mao('braco_d',(-17,-18,0),Rt,(-.25,-.6,-.75) if at else (-.32,.66,-.62),9,22,9,BRA,filhos=lambda R:[coluna('coluna',(0,0,0) if at else tuple(R.T@np.array([0,-3.,0])),rel(R,W))])
    be=mao('braco_e',(17,-18,0),Rt,(.35,.55,-.7) if at else (.22,.96,-.12),9,22,9,BRA)
    for l,q in((-1,bd),(1,be)): q['c']+=[C(-8 if l<0 else -6,-8,-7,14,12,14,ci),C(-5,11,-5,10,3,10,'s:orange_terracotta~luz1.15')]
    corpo=P('corpo',(0,8,0),euler(Rt),[C(-12,-22,-6,24,22,12,CAM),C(-13,-23,-7.5,26,16,15,'templo'),C(-12.5,-5,-7,25,7,14,'s:orange_terracotta~luz1.15'),C(-5,1,-7.5,10,10,1,'p:deserto:16,16,8,12,4:2,9~barra4')],[cab,bd,be])
    rs=((-22,0,3),(24,0,-3)) if at else ((-3,8,2),(4,-8,-2))
    p=lambda n,x,r:perna(n,x,9,0,r,9,15,9,PER,C(-5.5,8,-5.5,11,8,11,ar))
    return dict(tam=(128,128),p=[corpo,p('perna_d',-6.3,rs[0]),p('perna_e',6.3,rs[1])])
def _vaso(face,w,h,rng):
    T=VASO
    a=T[np.minimum(np.arange(h)*16//h if h>16 else np.arange(h),15)][:,(np.arange(w)+(16-w)//2)%16].copy(); a[...,3]=255; a[...,:3]*=gerar.LUZ[face]**.55; return a
from comum import _le
_le('vaso_lado','entity/decorated_pot/arms_up_pottery_pattern'); VASO=pega('vaso_lado'); DESENHO['vaso']=_vaso
def vaso(n,p,r): b_='s:terracotta~calmo'; return P(n,p,r,[C(-7,-14,-7,14,14,14,'vaso'),C(-3,-16,-3,6,2,6,b_),C(-4.5,-19,-4.5,9,3,9,b_)])
def _tapete(cor_,lista):
    def f(face,w,h,rng):
        T=pega(cor_); a=T[np.arange(h)%16][:,np.arange(w)%16].copy(); xx=np.arange(w)
        if face in('dir','esq'):                       # ponta do rolo: voltas do pano
            for y in range(h):
                for x in range(w):
                    if int(max(abs(x+.5-w/2),abs(y+.5-h/2)))%2==0: a[y,x,:3]=pega(lista)[y%16,x%16,:3]*.9
        else: a[:,(xx<2)|(xx>=w-2)|((xx>=5)&(xx<7))|((xx>=w-7)&(xx<w-5))]=pega(lista)[3,3]
        a[...,:3]=np.clip(a[...,:3]*gerar.LUZ[face]**.55,0,255); return a
    return f
DESENHO['tapete_v']=_tapete('red_wool','yellow_wool'); DESENHO['tapete_a']=_tapete('cyan_wool','white_wool')
def _manto(face,w,h,rng,liso=0):
    """pano do próprio zumbi do deserto, com uma barra listrada e franja"""
    a=np.zeros((h,w,4)); T=pega('deserto'); ps=T[17:24,20:28,:3].reshape(-1,3); ps=ps[ps[:,0]>170]
    for x in range(w):
        c=ps[rng.randrange(len(ps))]
        for y in range(h): 
            if rng.random()<.25: c=ps[rng.randrange(len(ps))]
            a[y,x]=(*c,255)
    if liso and face not in('cima','baixo'): a[...,:3]*=np.where((np.arange(h)[:,None]*2+np.arange(w)[None]//3)%7==0,.84,1)[...,None]
    elif face not in('cima','baixo'):
        a[h-5:h-3,:,:3]=pega('red_wool')[4:6][:,np.arange(w)%16,:3]; a[h-2:,::3,3]=0
        a[...,:3]*=np.where(np.arange(w)%6==0,.88,1)[None,:,None]
    if face=='baixo' and not liso: a[...,3]=0
    a[...,:3]=np.clip(a[...,:3]*gerar.LUZ[face]**.55,0,255); return a
DESENHO['manto']=_manto; DESENHO['pano']=lambda *a:_manto(*a,liso=1)
def c(pose='parado'):
    at=pose=='ataque'; Rt=gerar.rot((-10,0,0) if at else (14,0,0)); T='s:white_wool*e8cf98~calmo'
    pano='pano'
    cab=P('cabeca',(0,-20,-3),rel(Rt,gerar.rot((4,0,0))),[C(-6.5,-13,-7,13,13,13,CAB,*rosto('deserto',13,13)),C(-8.5,-15,-8.5,17,5,16,pano),C(-7,-18,-7,14,3,13,pano),C(-7.5,-4.5,-8,15,6,14,'s:red_wool~calmo'),C(-7.5,-10,-2,15,6,8,pano)],
        [P('ponta',(5,1,-7),(-10,0,-8),[C(-2.5,0,-1,5,12,1,'s:red_wool~calmo~barra3')])])
    carga=[P('trouxa',(0,-6,7),(0,0,0),[C(-10,-16,0,20,20,9,'s:brown_wool~calmo'),C(-10.5,-9,-.5,21,2,10,'s:dark_oak_planks'),C(-10.5,-1,-.5,21,2,10,'s:dark_oak_planks')],
        ([] if at else [vaso('vaso',(1,-16,5),(0,14,5))])+[P('rolo1',(0,-19 if at else 0,14 if not at else 5),(0,0,0),[C(-15,-4,-4,30,8,8,'tapete_v')]),P('rolo2',(0,8,6),(0,0,0),[C(-13,-3.5,-3.5,26,7,7,'tapete_a')])])]
    bd=mao('braco_d',(-12,-16,-1),Rt,(.22,-.92,-.30) if at else (-.30,.62,-.72),7,22,7,BRA,filhos=lambda R:[vaso('vaso',tuple(R.T@np.array([8.5,-1.,0])),rel(R,gerar.rot((-8,0,0))))] if at else [])
    be=mao('braco_e',(12,-16,-1),Rt,(-.22,-.92,-.30) if at else (.26,.80,-.55),7,22,7,BRA)
    corpo=P('corpo',(0,7,0),euler(Rt),[C(-9,-20,-5,18,21,10,CAM),C(-11,-21,-7,22,10,13,pano),C(-13,-17,-9,26,14,16,'manto')],[cab,bd,be]+carga)
    rs=((-18,0,4),(16,0,-4)) if at else ((-6,8,2),(8,-8,-2))
    p=lambda n,x,r:perna(n,x,7,0,r,7,17,7,PER)
    return dict(tam=(128,128),p=[corpo,P('saia',(0,7,0),(0,0,0),[C(-10,-4,-6.5,20,12,13,'manto')]),p('perna_d',-4.6,rs[0]),p('perna_e',4.6,rs[1])])
