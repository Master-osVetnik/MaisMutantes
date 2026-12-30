"""Zumbi Mutante nojento: G Derretendo, H Desmontando, I Bolhas. O corpo é que muda; nenhum objeto nem roupa nova."""
from comum import *
import math,random
from zumbi_simples import CAB,BRA,PER,CAMISA,PELE,MANGA,CALCA,PE
CAM='p:zumbi:16,16,8,12,4:2,12~topo'
def _cores(y0,y1,x0,x1):
    r=T_['zumbi'][y0:y1,x0:x1]; r=r[r[...,3]>100][:,:3]; r=r[np.argsort(r.sum(1))]; m=r.mean(0); return m+(r-m)*.62
VERDE=_cores(25,32,40,56); AZUL=_cores(22,27,16,40); ROXO=_cores(20,27,0,16)
def _escorre(cs,n):
    """cor que escorre em fios verticais, com a barra em pingos de até n pixels"""
    def g(face,w,h,rng):
        a=np.zeros((h,w,4)); lado=face not in('cima','baixo'); cor_=rng.randrange(len(cs)); y0=0
        for x in range(w):
            if x%2==0 or rng.random()<.3: cor_=rng.randrange(len(cs))
            c=cor_
            for y in range(h):
                if rng.random()<(.12 if lado else .4): c=min(len(cs)-1,max(0,c+rng.randrange(-9,10)))
                a[y,x]=(*cs[c],255)
            if lado and n:
                if x%2==0: y0=rng.randrange(0,min(n,h-1)+1)
                if y0: a[h-y0:,x,3]=0
        if face=='baixo' and n: a[...,3]=0
        a[...,:3]=np.clip(a[...,:3]*gerar.LUZ[face]**.55,0,255); return a
    return g
for nm,cs in(('pele',VERDE),('camisa',AZUL),('calca',ROXO)):
    for n in(0,3,5,8): DESENHO[f'{nm}_esc{n}']=_escorre(cs,n)
def _pocaz(face,w,h,rng):
    a=np.zeros((h,w,4)); 
    if face!='cima': return a
    f=[rng.uniform(0,6.28) for _ in range(3)]
    for y in range(h):
        for x in range(w):
            u,v=(x+.5-w/2)/(w/2),(y+.5-h/2)/(h/2); t=math.atan2(v,u); r=math.hypot(u,v); b=.84+.08*math.sin(3*t+f[0])+.06*math.sin(5*t+f[1])
            if r<b: cs=ROXO if r+rng.uniform(-.06,.06)<.70+.08*math.sin(4*t+f[2]) else VERDE; a[y,x]=(*cs[rng.randrange(len(cs)//4,len(cs))]*(.85 if r>b-.07 else 1),255)
    return a
DESENHO['poca_z']=_pocaz
def pingo(n,p,R,l,w=2,mat='pele'):
    """fio que pende na vertical, com a gota mais gorda na ponta"""
    return P(n,p,rel(R,I),[C(-w/2,0,-w/2,w,l,w,mat+'_esc0'),C(-w/2-.5,l-1,-w/2-.5,w+1,3,w+1,mat+'_esc0')])
def olho(x,y,l=3,a=2): return ('frente',x,y,l,a,OLHO)
# ---- G
def g(pose='parado'):
    """a pele escorre e as pernas já viraram uma poça em que ele desliza"""
    at=pose=='ataque'; an=pose=='andando'; Rt=gerar.rot({'parado':(6,0,3),'andando':(20,0,3),'ataque':(-6,0,0)}[pose]); s0=6 if at else 0
    dz=5 if an else 0                              # andando, a poça fica para trás
    base=P('perna_base',(0,0,0),(0,0,0),[C(-26,23,-24+dz*1.4,52,1,48,'poca_z'),C(-12,19,-10+dz,24,5,20,'calca_esc0'),C(-9,9-s0,-7+dz*.5,18,14+s0,14,'calca_esc0'),C(-13,18,-11+dz,26,6,22,'calca_esc3'),C(-11.5,15-s0/3,-9.5+dz*.8,23,7,19,'calca_esc5'),C(-9.8,10-s0/2,-7.5+dz*.5,20,10,15,'calca_esc5'),C(-8.5,3-s0,-6,17,13+s0,12,'calca_esc5')],
        [P('sapato_d',(-10,20.8,-13+dz),(-24,24,-8),[C(-3.5,-3,-4,7,4,8,PE)]),P('sapato_e',(12,20.4,-9+dz),(12,-38,14),[C(-3.5,-3,-4,7,4,8,PE)])])
    Rc=gerar.rot({'parado':(10,0,-9),'andando':(2,0,-9),'ataque':(-4,0,6)}[pose])
    # um olho no lugar e o outro escorregando pelo rosto
    cab=P('cabeca',(0,-18,-1.5),rel(Rt,Rc),[C(-6.5,-12.5,-7,13,13,13,CAB,olho(2,5),olho(8,8),('frente',8,5,3,1,'#4a6a30'),('frente',9,6,1,2,'#3f5c29')),C(-7,-13,-7.4,14,3,14,'pele_esc3'),C(-7,-1.4,-7.5,14,9,14,'pele_esc8'),C(-7.4,-9,-2,15,13,9,'pele_esc8')],
        [pingo('q1',(-4,3,-6.5),Rc,7),pingo('q2',(1.5,3,-6.8),Rc,11),pingo('q3',(5.5,3,-5),Rc,5)])
    def braco(l,s):
        d1,d2={'parado':((.10*s,.12,-1),(.05*s,.62 if s<0 else .85,-.8)),'andando':((.10*s,.05,-1),(.05*s,.45 if s<0 else .7,-.9)),'ataque':((.30*s,-.85,-.5),(.12*s,-.45,-.95))}[pose]
        R1=eixo(d1,(0,-1,0)); R2=eixo(d2,(0,-1,0)); L=lambda i:(6,10,7,13)[(i+(s>0))%4]
        fore=P('ante_'+l,(0,11,0),rel(R1,R2),[C(-3,-2,-3,6,9,6,PELE),C(-2.5,6,-2.5,5,8,5,'pele_esc0'),C(-3.5,-3,-3.5,7,9,7,'pele_esc3')],[pingo(f'p{l}3',(0,13,0),R2,9 if not at else 6,3),pingo(f'p{l}4',(1.5,5,0),R2,L(0)),pingo(f'p{l}5',(-1.5,9,0),R2,L(1))])
        return P('braco_'+l,(10.8*s,-15.5,0),rel(Rt,R1),[C(-3.5,-3.5,-3.5,7,15,7,PELE),C(-4,-4,-4,8,9,8,MANGA),C(-4.4,-4.4,-4.4,9,12,9,'camisa_esc5')],[pingo(f'p{l}1',(-1.5,5,1),R1,L(2),2,'camisa'),pingo(f'p{l}2',(1.5,9,1),R1,L(3)),fore])
    corpo=P('corpo',(0,5-s0,0),euler(Rt),[C(-8,-19,-4.5,16,20,9,CAMISA),C(-8.6,-19.5,-5.5,17,26,11,'camisa_esc8'),C(-9.2,-19.8,-6,18,13,12,'camisa_esc8')],[cab,braco('d',-1),braco('e',1)])
    return dict(tam=(256,128),p=[base,corpo])
# ---- H
def fio(n,a,b,gordo=2,folga=0,mat='carne'):
    """fio de carne esticado de a até b, em três pedaços, com barriga para baixo"""
    a,b=np.array(a,float),np.array(b,float); ps=[a+(b-a)*t+np.array([0,folga*4*t*(1-t),0]) for t in(0,.34,.67,1)]; r=[]
    for i in range(3):
        v=ps[i+1]-ps[i]; l=np.linalg.norm(v); w=gordo if i!=1 else max(1,gordo-1); f=(0,0,-1) if abs(v[2])<.9*l else (0,-1,0)
        r.append(P(f'{n}{i}',tuple(ps[i]),euler(eixo(v,f)),[C(-w/2,-.5,-w/2,w,int(math.ceil(l))+1,w,mat)]))
    return r
CARNE=np.array([cor(c) for c in('#5f7a3c','#6c8844','#7c974c','#8fa75a','#a3b86c')])
_carne=_escorre(CARNE,0)
DESENHO['carne']=_carne
DESENHO['toco']=lambda f,w,h,r:_carne(f,w,h,r)*[.70,.74,.66,1]
def h(pose='parado'):
    """está se soltando: cabeça, cintura e um braço só presos por fios de carne esticados"""
    at=pose=='ataque'; an=pose=='andando'; Rt=gerar.rot({'parado':(4,0,-7),'andando':(12,0,-10),'ataque':(16,-24,-4)}[pose])
    # tudo no eixo do tronco, para os fios ligarem as pontas certas
    hc=np.array({'parado':(7.5,-24.6,-3),'andando':(9.5,-24.2,-7),'ataque':(4,-25.2,-8)}[pose],float); Rc=gerar.rot({'parado':(6,0,24),'andando':(14,0,32),'ataque':(-4,8,14)}[pose])
    ch=lambda v:hc+Rc@np.array(v,float)
    cab=P('cabeca',tuple(hc),euler(Rc),[C(-6.5,-12.5,-6.5,13,13,13,CAB,*rosto('zumbi',13,13)),C(-3.5,.2,-3.5,7,1,7,'toco')])
    pesc=[]
    for i,(x,z) in enumerate(((-3,-2),(0,2),(3,-1),(1,-3))): pesc+=fio(f'pc{i}',(x,-19.5,z),ch((x*.9,1,z)),3 if i<2 else 2)
    bd=mao('braco_d',(-11.5,-16,0),Rt,(-.04,.05,-1) if not at else (-.55,.35,.55),7,23,7,BRA,frente=(0,-1,0))
    # braço quase solto: coto na camisa, antebraço pendurado
    dU={'parado':(.35,.75,-.5),'andando':(.35,.7,-.6),'ataque':(.25,-.12,-1)}[pose]; RU=Rt.T@eixo(dU,(0,-1,0) if at else (0,0,-1)); om=np.array([11.5,-16.,0]); pu=om+RU@np.array([0,8.,0])
    coto=P('braco_e',tuple(om),euler(RU),[C(-3.5,-3.5,-3.5,7,11,7,MANGA+'~barra3'),C(-3,-3,-3,6,11,6,'toco')])
    dF={'parado':(.05,1,-.12),'andando':(.05,.95,.25),'ataque':(-.10,.12,-1)}[pose]; RF=Rt.T@eixo(dF,(0,-1,0) if at else (0,0,-1)); gap={'parado':(1.5,8,-1),'andando':(1.5,9,2.5),'ataque':(-2,1,-24)}[pose]; pf=pu+Rt.T@np.array(gap,float)
    ante=P('ante_e',tuple(pf),euler(RF),[C(-3.5,0,-3.5,7,17,7,PELE),C(-3,-.8,-3,6,1,6,'toco')]); fb=[]
    for i,(x,z) in enumerate(((-2,-1.5),(2,-1),(0,2))): fb+=fio(f'fb{i}',pu+RU@np.array([x,-1.,z]),pf+RF@np.array([x,0,z]),2 if i else 3,(0,2,4)[i] if not at else (0,2,-1)[i])
    # cintura aberta: o tronco escorregou para o lado; os fios vão até a calça
    quad=np.array([0,5.,0]); pt=np.array([2.5 if not at else 1.5,2.3,0]); W2=lambda v:Rt.T@(quad+np.array(v,float)-pt); fc=[]
    for i,(x,z) in enumerate(((-6,-2.5),(-2.5,2),(1.5,-3),(5,1),(-4.5,1.5))): fc+=fio(f'fc{i}',(x,-2.5,z),W2((x*.95,.5,z)),3 if i%2==0 else 2)
    corpo=P('corpo',tuple(pt),euler(Rt),[C(-8,-19.5,-4.5,16,16,9,CAMISA),C(-8.4,-19.9,-5,17,19,10,CAMISA+'~barra5'),C(-7,-4,-3.5,14,1,7,'toco')],[cab,bd,coto,ante,*pesc,*fb,*fc])
    quadril=P('quadril',(0,5,0),(0,0,0),[C(-8,0,-4.5,16,4,9,CALCA+'~topo'),C(-7,-.6,-3.5,14,1,7,'toco')])
    rs={'parado':((-6,4,2),(8,-6,-2)),'andando':((-27,0,1),(25,0,-1)),'ataque':((-24,0,4),(20,0,-4))}[pose]
    return dict(tam=(256,128),p=[quadril,corpo,perna('perna_d',-4.2,8,0,rs[0],7,14,7,PER),perna('perna_e',4.2,8,0,rs[1],7,14,7,PER)])
# ---- I
PUS=[cor(c) for c in('#5c7f38','#7b9a3e','#9db246','#bcc957','#d6dc78','#eef0b4')]
def _pus(face,w,h,rng):
    """bolha: verde da pele na beira, amarelada no meio, ponta clara"""
    a=np.zeros((h,w,4)); a[...,3]=255; cx,cy=w/2-.6,h*(.42 if face not in('cima','baixo') else .5)
    for y in range(h):
        for x in range(w):
            e=math.hypot((x+.5-cx)/(w/2),(y+.5-cy)/(h/2)); a[y,x,:3]=PUS[int(min(5,max(0,round(4.9-4.3*e+rng.uniform(-.35,.35)))))]
    if face=='baixo': a[...,:3]*=.8
    a[...,:3]=np.clip(a[...,:3]*gerar.LUZ[face]**.45,0,255); return a
DESENHO['pus']=_pus
DESENHO['pus_oco']=lambda f,w,h,r:_pus(f,w,h,r)*[.62,.66,.5,1]
def bolha(n,p,d,estoura=False,k=1):
    """bolha arredondada: um cubo e três placas; d é o diâmetro"""
    d=int(round(d*k)); r=d/2; c=max(1,d//5); m=d-2*c
    if estoura:                                    # estourada: só a casca aberta em volta de um buraco
        return P(n,p,(0,0,0),[C(-r+c,-r+c,-r+c,m,m,m,'pus_oco'),C(-r,-r,-r+c,c+1,d-1,m,'pus'),C(r-c-1,-r+1,-r+c,c+1,d-2,m,'pus'),C(-r+c,-r+2,-r,m,d-3,c+1,'pus')])
    return P(n,p,(0,0,0),[C(-r+c,-r+c,-r,m,m,d,'pus'),C(-r,-r+c,-r+c,d,m,m,'pus'),C(-r+c,-r,-r+c,m,d,m,'pus')])
def i(pose='parado'):
    """um lado do corpo tomado por bolhas de pus, que estouram no ataque"""
    at=pose=='ataque'; k=1.18 if at else 1; Rt=gerar.rot({'parado':(5,0,9),'andando':(11,0,12),'ataque':(-8,-22,6)}[pose])
    cab=P('cabeca',(-1,-19,-1),rel(Rt,gerar.rot((3,0,-10) if not at else (6,14,-8))),[C(-6.5,-13,-7,13,13,13,CAB,*rosto('zumbi',13,13))],[bolha('bc1',(6,-11,0),9,k=k),bolha('bc2',(6.8,-4,-3.5),6,k=k),bolha('bc3',(1.5,-13.2,3.5),6,k=k),P('bc4',(3.6,-10.4,-7),(0,0,0),[C(-1,-1,-1,2,2,2,'pus')])])
    bd=mao('braco_d',(-11.5,-16,0),Rt,{'parado':(-.02,.06,-1),'andando':(-.02,-.05,-1),'ataque':(-.5,.35,-.6)}[pose],7,23,7,BRA,frente=(0,-1,0))
    be=mao('braco_e',(12.5,-14.5,0),Rt,{'parado':(.16,.24,-1),'andando':(.16,.18,-1),'ataque':(.55,-.35,-.8)}[pose],7,22,7,BRA,frente=(0,-1,0))
    be['f']+=[bolha('bb1',(3,9,-2),8,k=k),bolha('bb2',(0,15,-3.5),6,k=k),bolha('bb3',(3.2,17,2),5,k=k)]
    # o grande cacho sai do ombro e desce pelas costelas e pelas costas, rasgando a camisa
    cacho=[bolha('bt1',(9.5,-20,3.5),15,estoura=at,k=1),bolha('bt2',(9,-7,4),12,k=k),bolha('bt3',(9.5,-6.5,-3.5),8,k=k),bolha('bt4',(2.5,-14,6.5),9,k=k),bolha('bt5',(5,-11.5,-5.5),6,k=k),bolha('bt6',(7,.5,-1),7,k=k)]
    gs=[]
    if at:
        rng=random.Random(3)
        for j in range(26):                        # pus espirrando da bolha que estourou
            a,b,r=rng.uniform(-2.5,-.5),rng.uniform(-.2,1.25),rng.uniform(9,30); s=rng.choice((2,2,3,3,4)); gs.append(P(f'gt{j}',(9.5+r*math.cos(a)*math.cos(b),-23+r*math.sin(a)*.8,3.5-r*math.sin(b)),(rng.uniform(0,90),rng.uniform(0,90),0),[C(-s/2,-s/2,-s/2,s,s,s,'pus')]))
    corpo=P('corpo',(0,2,0),euler(Rt),[C(-8,-19.5,-4.5,16,21,9,PELE),C(-8.4,-20,-5,15,20,10,CAMISA+'~barra4'),C(-8.2,-1,-4.7,16,3,9,CALCA)],[cab,bd,be,*cacho,*gs])
    rs={'parado':((-6,4,2),(7,-6,-3)),'andando':((-26,0,1),(22,0,-3)),'ataque':((-20,0,4),(18,0,-4))}[pose]
    pe=perna('perna_e',4.8,2,0,rs[1],7,20,7,PER); pe['f']=[bolha('bp1',(3.2,6,-1.5),7,k=k),bolha('bp2',(2,13,2.5),5,k=k)]
    return dict(tam=(256,128),p=[corpo,perna('perna_d',-4.2,2,0,rs[0],7,20,7,PER),pe])
