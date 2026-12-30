"""Afogado Mutante: A Âncora, B Escafandrista, C Náutilo."""
from comum import *
CAB='p:afogado:0,0,8,8,8'; CAM='p:afogado:16,16,8,12,4'; BD='p:afogado:40,16,4,12,4'; BE='p:afogado:32,48,4,12,4'; PD='p:afogado:0,16,4,12,4'; PE='p:afogado:16,48,4,12,4'
def algas(n,x,y,z,l,ry=0): return P(n,(x,y,z),(0,ry,0),[C(-3,0,0,6,l,0,'algas')])
def _algas(face,w,h,rng):
    a=np.zeros((h,w,4)); 
    if face not in('frente','tras'): return a
    c=pega('afogado')[8:10,8:12,:3].reshape(-1,3); c=c[c[:,1]>c[:,2]*2] if (c[:,1]>c[:,2]*2).any() else c
    for x in range(w):
        l=h-rng.randrange(0,max(2,h//2))
        for y in range(l): a[y,x]=(*(c[rng.randrange(len(c))]*(.8+.25*((x+y//2)%3==0))),255)
    return a
DESENHO['algas']=_algas
def ancora(n,p,r):
    m='s:anvil~luz1.25'; q='s:anvil~luz1.45'
    unha=lambda s:P(n+('e' if s>0 else 'd'),(0,32,0),(0,0,-62*s),[C(-2.5,-1,-2.5,5,13,5,m)],[P(n+('e2' if s>0 else 'd2'),(0,11,0),(0,0,-48*s),[C(-2.5,0,-2.5,5,8,5,m),C(-4,6,-3,8,3,6,q)])])
    return P(n,p,r,[C(-2.5,0,-2.5,5,33,5,m),C(-11,4,-2,22,4,4,'b:stripped_dark_oak_log'),C(-12,3.5,-2.5,3,5,5,q),C(9,3.5,-2.5,3,5,5,q),C(-3,30,-3,6,6,6,q),
      C(-3.5,-8,-1,7,2,2,q),C(-3.5,-2,-1,7,2,2,q),C(-3.5,-6,-1,2,4,2,q),C(1.5,-6,-1,2,4,2,q)],[unha(1),unha(-1)])
def a(pose='parado'):
    at=pose=='ataque'; Rt=gerar.rot((16,26,0) if at else (6,0,0)); Rcab=gerar.rot((4 if at else 2,0,4))
    cab=P('cabeca',(0,-20,-1),rel(Rt,Rcab),[C(-7,-14,-8,14,14,14,CAB,*rosto('afogado',14,14))],[algas('alga1',-4,-13,6.3,20),algas('alga2',3,-12,6.4,16),P('alga3',(-7.3,-12,2),(0,90,0),[C(-3,0,0,6,13,0,'algas')])])
    if at: dD=(-.35,-.45,-.80); W=eixo((-.25,-.62,-.75),(0,-.7,.7))
    else: dD=(-.62,.62,-.48); W=eixo((0,1,.0),(0,0,-1))
    seg=lambda R:[ancora('ancora',(0,0,0) if at else tuple(R.T@np.array([-1,-19.,0.])),rel(R,W))]
    bd=mao('braco_d',(-15,-16,0),Rt,dD,8,22,8,BD,filhos=seg)
    be=mao('braco_e',(15,-16,0),Rt,(.75,.45,.35) if at else (.24,.95,-.2),8,22,8,BE,filhos=lambda R:[corrente('solta',(1,2,0),rel(R,gerar.rot((0,0,-14 if at else 0))),13)])
    volta=[P('volta1',(0,-11,0),(0,0,24),[C(-12.5,-1.5,-7.5,25,3,15,'c:chain')]),P('volta2',(0,-9,0),(0,0,-20),[C(-12.5,-1.5,-7.5,25,3,15,'c:chain')])]
    corpo=P('corpo',(0,8,0),euler(Rt),[C(-11,-20,-6,22,20,12,CAM),C(-12,-21,-5,24,6,10,'p:afogado:40,16,4,12,4:0,3~topo'),C(-9,-1,-5.5,18,3,11,'p:afogado:0,16,4,12,4:0,3')],[cab,bd,be]+volta)
    rs=((-20,0,4),(26,0,-4)) if at else ((-4,8,3),(6,-10,-3))
    return dict(tam=(128,128),p=[corpo,perna('perna_d',-5.5,8,0,rs[0],8,17,8,PD),perna('perna_e',5.5,8,0,rs[1],8,17,8,PE)])
def b(pose='parado'):
    at=pose=='ataque'; Rt=gerar.rot((12,-22,0) if at else (5,0,0)); cu='n:oxidized_copper'; ce='n:weathered_copper'; lona='s:spruce_planks~calmo~luz1.1'
    vid='s:tube_coral_block~calmo~luz.45'
    capa=P('capacete',(0,-21,0),rel(Rt,gerar.rot((4,-6 if at else 0,0))),[C(-6,-15,-7,12,14,12,CAB,*rosto('afogado',12,14)),
      C(-10,-18,-5,20,18,15,cu),C(-8,-21,-7,16,3,16,cu),C(-9,-2,-10,18,3,18,ce),C(-8,-18,-10,16,4,6,cu),C(-10,-16,-9,4,14,6,cu),C(6,-16,-9,4,14,6,cu),
      C(-7,-15.5,-11,14,2,2,ce),C(-7,-3,-11,14,2,2,ce),C(-8,-14,-11,2,12,2,ce),C(6,-14,-11,2,12,2,ce),C(-11,-13,-1,1,8,8,ce,('dir',2,2,4,4,'#1d3a44')),C(10,-13,-1,1,8,8,ce,('esq',2,2,4,4,'#1d3a44')),C(-2,-23,-1,4,2,4,ce)])
    capa['c'][1]['m']=cu+'~vaziofrente'
    # a mangueira de ar cortada sai de trás do capacete e termina na mão
    mg='s:anvil~luz.95'
    bico=[C(-2.5,0,-2.5,5,5,5,ce)]
    def mang(R): 
        if at: return [P('mang0',(0,1,0),rel(R,eixo((-.2,-.5,-.85))),[C(-1.5,-3,-1.5,3,14,3,mg)],[P('mang1',(0,10,0),(28,0,0),[C(-1.5,0,-1.5,3,14,3,mg)],[P('mang2',(0,13,0),(34,0,0),[C(-1.5,0,-1.5,3,12,3,mg)],[P('mang3',(0,11,0),(20,0,0),bico)])])])]
        return [P('mang0',(0,1,0),rel(R,eixo((0,1,0))),[C(-1.5,-3,-1.5,3,9,3,mg)],[P('mang1',(0,5,0),(-40,0,0),[C(-1.5,0,-1.5,3,6,3,mg)],[P('mang2',(0,5,0),(-45,0,0),bico)])])]
    luva='s:dark_oak_planks~calmo'
    bd=mao('braco_d',(-14.5,-16,0),Rt,(-.45,.0,-.9) if at else (-.25,.92,-.3),9,21,9,BD,filhos=mang); bd['c']+=[C(-5,-4,-5,10,10,10,lona),C(-5,13,-5,10,2,10,ce)]
    be=mao('braco_e',(14.5,-16,0),Rt,(.6,.7,.1) if at else (.22,.96,-.14),9,21,9,BE); be['c']+=[C(-5,-4,-5,10,16,10,lona),C(-5,12,-5,10,2,10,ce)]
    tubo=P('tubo0',(0,-30,9),(62,0,0),[C(-1.5,0,-1.5,3,9,3,mg)],[P('tubo1',(0,8,0),(-50,0,10),[C(-1.5,0,-1.5,3,14,3,mg)],[P('tubo2',(0,13,0),(-20,0,16),[C(-1.5,0,-1.5,3,10,3,mg),C(-2,9,-2,4,2,4,ce)])])])
    corpo=P('corpo',(0,9,0),euler(Rt),[C(-11,-20,-7,22,21,14,lona),C(-12,-21,-9,24,5,18,cu),C(-6,-13,-8.5,12,9,2,ce,('frente',2,2,8,1,'#2f5d4c'),('frente',2,5,8,1,'#2f5d4c')),C(-12,-3,-8,24,4,16,luva),C(-3,-4,-9,6,6,2,'n:iron_block~luz.7'),C(-8,-3.5,-9,4,5,2,'s:anvil~luz1.2'),C(4,-3.5,-9,4,5,2,'s:anvil~luz1.2')],[capa,bd,be,tubo])
    rs=((-22,0,3),(20,0,-3)) if at else ((-3,6,2),(4,-8,-2))
    def pern(n,x,r,m): return P(n,(x,9,0),r,[C(-4,0,-4,8,14,8,m),C(-4.5,-1,-4.5,9,9,9,lona+'~barra3'),C(-5.5,9,-7.5,11,8,13,'n:anvil~luz1.15'),C(-6,14,-8,12,3,14,ce)])
    return dict(tam=(128,128),p=[corpo,pern('perna_d',-5.8,rs[0],PD),pern('perna_e',5.8,rs[1],PE)])
_co=lambda:(lambda t:t[t[...,3]>100][:,:3])(pega('@nautilus_shell'))
GIRO=np.radians(165); K_=.44                       # onde a concha se abre, e quanto ela encolhe a cada volta
def _raio(X,Y,D):
    """(distância do centro, borda de fora naquele ângulo, quanto da volta já andou)"""
    v=((np.arctan2(Y,X)-GIRO)%(2*np.pi))/(2*np.pi); return np.hypot(X,Y),D/2*K_**v,v
def _concha(face,w,h,rng):
    """lado da concha: espiral que cresce, com chamas marrons por fora, nas cores do náutilo do jogo"""
    a=np.zeros((h,w,4)); 
    if face not in('dir','esq'): return a
    cs=_co(); cs=cs[np.argsort(cs.sum(1))]; esc,med,cla=cs[len(cs)//12],cs[len(cs)//3],cs[-len(cs)//6]
    for y in range(h):
        for x in range(w):
            r,R_,v=_raio(x+.5-w/2,y+.5-h/2,w)
            if r>R_: continue
            volta=0
            while r<R_*K_ and volta<4: R_*=K_; volta+=1
            f=r/R_; c=cla                               # 1 = borda de fora da volta
            if volta==0 and f>K_+.10 and int(v*13+(1-f)*2.2)%2==0: c=med       # chamas só na volta de fora
            if R_-r<1.3 and volta==1: c=esc
            if volta==1 and f<.62: c=med
            if volta>=2: c=esc
            a[y,x]=(*np.clip(c*rng.uniform(.96,1.04),0,255),255)
    return a if face=='esq' else a[:,::-1]
DESENHO['concha']=_concha
def _casca(face,w,h,rng):
    cs=_co(); cs=cs[np.argsort(cs.sum(1))]; med,cla=cs[len(cs)//3],cs[-len(cs)//5]; yy,xx=np.mgrid[0:h,0:w]; a=np.zeros((h,w,4)); a[...,3]=255
    o=np.array([rng.choice((0,0,1)) for _ in range(w)])[None,:]; k=((yy+o)//3)%3==0; a[...,:3]=np.where(k[...,None],med,cla)*np.array([[rng.uniform(.95,1.04) for _ in range(w)] for _ in range(h)])[...,None]*gerar.LUZ[face]**.5; a[...,:3]=np.clip(a[...,:3],0,255); return a
DESENHO['casca']=_casca
def tridente(n,p,r):
    m='s:prismarine_bricks~calmo'; q='s:prismarine_bricks~luz1.12~calmo'
    return P(n,p,r,[C(-1.5,-26,-1.5,3,52,3,m),C(-6.5,25,-1.5,13,3,3,q),C(-1.5,26,-1.5,3,13,3,q),C(-6.5,27,-1.5,3,9,3,q),C(3.5,27,-1.5,3,9,3,q),C(-2.5,-28,-2.5,5,4,5,q)])
def c(pose='parado'):
    at=pose=='ataque'; Rt=gerar.rot((26,0,0) if at else (18,0,0)); D=34; w=15
    # raio da concha em degraus: fatias que formam o disco
    fat=[]; g=np.arange(D)+.5-D/2
    for i in range(0,D,4):                            # cada fatia acompanha a borda da espiral
        ls=[[zz for zz in g if (lambda q:q[0]<=q[1])(_raio(zz,yy,D))] for yy in g[i:i+4]]
        if all(ls): z0=int(max(min(l) for l in ls)+.5); z1=int(min(max(l) for l in ls)+.5); fat+=[C(-w/2+1,-D/2+i,z0,w-2,len(ls),z1-z0,'casca')] if z1-z0>1 else []
    concha=P('concha',(0,-15,17),rel(Rt,gerar.rot((-4 if not at else 8,0,0))),[C(-w/2,-D/2,-D/2,w,D,D,'concha')]+fat)
    cab=P('cabeca',(0,-19,-3),rel(Rt,gerar.rot((2,0,-3))),[C(-6.5,-13,-9,13,13,13,CAB,*rosto('afogado',13,13))],[P('alga1',(-6.8,-11,-2),(0,90,0),[C(-3,0,0,6,14,0,'algas')]),P('alga2',(6.8,-11,-2),(0,90,0),[C(-3,0,0,6,11,0,'algas')])])
    W=eixo((.05,.10,-1),(0,-1,0)) if at else eixo((-.05,-1,-.06),(0,0,-1))
    bd=mao('braco_d',(-12,-15,-1),Rt,(-.15,-.05,-1) if at else (-.45,.62,-.65),7,22,7,BD,filhos=lambda R:[tridente('tridente',(0,0,0) if at else tuple(R.T@np.array([0,-5.5,0])),rel(R,W))])
    be=mao('braco_e',(12,-15,-1),Rt,(.5,.8,.25) if at else (.20,.93,-.30),7,22,7,BE)
    corpo=P('corpo',(0,6,2),euler(Rt),[C(-9,-19,-5,18,20,10,CAM),C(-9.5,-17,-5.5,3,17,11,'s:dried_kelp_side~luz1.1'),C(6.5,-17,-5.5,3,17,11,'s:dried_kelp_side~luz1.1')],[cab,bd,be,concha])
    rs=((-26,0,3),(24,0,-3)) if at else ((-8,8,2),(8,-8,-2))
    return dict(tam=(128,128),p=[corpo,perna('perna_d',-4.8,6,2,rs[0],7,19,7,PD),perna('perna_e',4.8,6,2,rs[1],7,19,7,PE)])
