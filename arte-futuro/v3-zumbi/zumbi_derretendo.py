"""Zumbi Mutante, variações do Derretendo: J Pingando (leve), K Meio Derretido (um lado só), L Desabando (pesado, ainda com pernas)."""
from comum import *
from comum import _mat
import math,random
import zumbi_nojento as NJ
from zumbi_simples import CAB,BRA,PER,CAMISA,PELE,MANGA,CALCA,PE
TOM=dict(pele=(PELE,NJ.VERDE),camisa=(CAMISA,NJ.AZUL),calca=('p:zumbi:0,16,4,12,4:0,8~topo',NJ.ROXO))
def _perfil(w,h,s,rng):
    """até onde cada coluna escorreu: pingos de larguras diferentes, que afinam para a ponta"""
    L=[max(1,s+rng.randrange(-1,2)) for _ in range(w)]; x=rng.randrange(0,2)
    while x<w:
        W=rng.choice((1,2,3,3,4)); l=s+int((h-s)*rng.uniform(.25,1.0))
        for i in range(W):
            if x+i<w: e=min(i,W-1-i); L[x+i]=max(L[x+i],l-(0 if e or W<3 else rng.randrange(2,5)))
        x+=W+rng.choice((0,1,1,2))
    return L
def _capa(t,s,furos=0):
    """pele, camisa ou calça escorrida: em cima a textura do zumbi, embaixo os pingos; s = quanto fica inteiro"""
    base,cs=TOM[t]
    def g(face,w,h,rng):
        if face in('cima','baixo'):
            a=_mat(base,face,w,h,rng)
            if face=='baixo': a[...,3]=0
            return a
        a=_mat(base,face,w,h,rng); q=max(1,int(h*s)); L=_perfil(w,h,q,rng); lz=gerar.LUZ[face]**.55
        for x in range(w):
            c=cs[rng.randrange(len(cs)//3,len(cs))]
            for y in range(max(0,q-3),h): a[y,x,:3]=a[y,x,:3]*.35+c*lz*.65 if y<L[x] else 0
            a[L[x]:,x,3]=0
            if L[x]<=h: a[L[x]-1,x,:3]=np.minimum(255,a[L[x]-1,x,:3]*1.22)      # brilho na ponta do pingo
        for _ in range(furos):                     # buracos compridos onde cedeu
            rx,ry=rng.uniform(1.2,2.4),rng.uniform(2,3.6); cx,cy=rng.uniform(2.5,w-2.5),rng.uniform(3,max(4,q-2)); yy,xx=np.mgrid[0:h,0:w]; m=((xx+.5-cx)/rx)**2+((yy+.5-cy)/ry)**2; a[m<1,3]=0; a[(m>=1)&(m<1.9),:3]*=.78
        return a
    return g
for t in TOM:
    for s in(1,3,6,8):
        for f in(0,1,2): DESENHO[f'{t}{s}{"f"*f}']=_capa(t,s/10,f)
DESENHO['boca']=lambda f,w,h,r:np.array([[(*(cor('#1b2a14')*r.uniform(.85,1.15)),255) for _ in range(w)] for _ in range(h)])
DESENHO['fundo']=lambda f,w,h,r:np.array([[(*(cor('#33491f')*r.uniform(.85,1.15)*gerar.LUZ[f]**.5),255) for _ in range(w)] for _ in range(h)])
def _poca(t):
    cs=TOM[t][1]
    def g(face,w,h,rng):
        a=np.zeros((h,w,4))
        if face!='cima': return a
        f=[rng.uniform(0,6.28) for _ in range(3)]
        for y in range(h):
            for x in range(w):
                u,v=(x+.5-w/2)/(w/2),(y+.5-h/2)/(h/2); t_=math.atan2(v,u); r=math.hypot(u,v); b=.80+.12*math.sin(3*t_+f[0])+.07*math.sin(5*t_+f[1])
                if r<b: a[y,x]=(*np.minimum(255,cs[rng.randrange(len(cs)//3,len(cs))]*(.8 if r>b-.12 else 1.12 if b-.3<r<b-.2 else 1)),255)
        return a
    return g
for t in TOM: DESENHO['poca_'+t]=_poca(t)
def fio(n,p,R,l,w=3,mat='pele',d=(0,1,0)):
    """pingo comprido: engrossa em cima, afina até 1 pixel e termina numa gota"""
    W=I if d==(0,1,0) else eixo(d,(0,-1,0) if abs(d[2])>.7 else (0,0,-1)); cs=[]; y=0; m={'pele':'pele_esc0','camisa':'camisa_esc0','calca':'calca_esc0'}[mat]
    for i,ww in enumerate(range(w,0,-1)): q=max(2,int(round(l*(.29 if i<w-1 else 1-.29*(w-1))))); cs.append(C(-ww/2,y,-ww/2,ww,q+1,ww,m)); y+=q
    g=2 if w<4 else 3; cs+=[C(-g/2,y-1,-g/2,g,g,g,m)]+([C(-.5,y-2,-.5,1,1,1,m)] if g==3 else []); return P(n,p,rel(R,W),cs)
def cortina(n,p,R,w,l,z,mat): return P(n,p,rel(R,I),[C(-w/2,0,-z,w,l,z,mat)])
def fatias(nome,mat,W,H,D,enf,cortes,p0,k=.86):
    """caixa W x H x D cortada em fatias em pé; cada uma desce o quanto escorreu: cortes=[(largura, desce, estica)]"""
    rng=random.Random(nome); M={f:_mat(mat,f,*(dict(cima=(W,D),baixo=(W,D),dir=(D,H),esq=(D,H)).get(f,(W,H))),rng) for f in gerar.FACES}
    for f,x,y,l,a,c in enf: M[f][y:y+a,x:x+l,:3]=cor(c)
    cs=[]; x=0
    for i,(w,dy,mais) in enumerate(cortes):
        def g(face,ww,hh,r,x=x,w=w,i=i):
            m=M[face]
            if face in('frente','cima','baixo'): m=m[:,x:x+w]
            elif face=='tras': m=m[:,W-x-w:W-x]
            elif not((face=='dir' and i==0) or (face=='esq' and i==len(cortes)-1)): m=m*[k,k,k,1]
            if len(m)<hh:                           # esticou: repete as últimas linhas, em fios
                m=np.concatenate([m,m[-3:][np.array([r.randrange(3) for _ in range(hh-len(m))])]])
            return m.copy()
        DESENHO[f'{nome}_{i}']=g; cs.append(C(p0[0]+x,p0[1]+dy,p0[2],w,H+mais,D,f'{nome}_{i}')); x+=w
    assert x==W,(nome,x); return cs
SOMBRA='#2f4520'
def pronto2(nome,m):
    """como pronto(), mas as poças já nascem no chão"""
    r=monta(nome,m); d=24-medidas(dict(p=[p for p in m['p'] if p['n'].startswith('perna')]))[1][1]
    for p in m['p']:
        if not p['n'].startswith('poca'): p['p']=(p['p'][0],p['p'][1]+d,p['p'][2])
    return r
# ---- J
def j(pose='parado'):
    """de pé e inteiro: escorrem o rosto, o queixo e os braços; as mãos viraram pingos"""
    at=pose=='ataque'; an=pose=='andando'; Rt=gerar.rot({'parado':(5,0,2),'andando':(10,0,3),'ataque':(16,-10,0)}[pose]); Rc=gerar.rot({'parado':(3,0,-6),'andando':(4,0,-8),'ataque':(-6,-4,6)}[pose]); ab=2 if at else 0
    olhos=[('frente',2,5,3,2,OLHO),('frente',9,7,4,2,OLHO),('esq',0,7,2,2,OLHO),('frente',9,5,3,2,SOMBRA),('frente',10,9,2,1,SOMBRA)]
    bochecha=C(-7,-5,-3,14,13,10,'pele3')
    cab=P('cabeca',(0,-19,-1.5),rel(Rt,Rc),[C(-6.5,-14,-7,13,10,13,'p:zumbi:0,0,8,8,8:0,6',*olhos),C(-5.5,-5,-6,11,6+ab,11,'boca'),C(-6,-1.5+ab,-8,12,4,12,PELE),C(-6.5,-1.8+ab,-8.5,13,10,13,'pele3'),bochecha,C(-7,-14.4,-6,14,7,13,'pele1')],
        [fio('q1',(-3.5,1+ab,-7.5),Rc,9,3),fio('q2',(1,1+ab,-7.5),Rc,15,3),fio('q3',(4.8,0+ab,-6.5),Rc,7,2),fio('m2',(3.5,-5,-6.6),Rc,3+ab,1)])
    def braco(l,s):
        dd={'parado':(.04*s,.12 if s<0 else .24,-1),'andando':(.04*s,.05 if s<0 else .30,-1),'ataque':(-.15,-.55,-1) if s<0 else (.12,.25,-1)}[pose]; R=eixo(dd,(0,-1,0)); solta=at and s<0
        dedo=(0,1,0) if not solta else (-.12,-.05,-1)
        fs=[fio(f'd{l}{i}',(x,17.5,z),R,L*(1.15 if solta else 1),w,'pele',dedo if not solta else (x*.09-.05,-.10+z*.1,-1)) for i,(x,z,L,w) in enumerate(((-2.2,-1,15,3),(0,1.5,9,2),(1.8,-1.6,19 if s<0 else 13,3),(2.4,1.8,7,2)))]
        return P('braco_'+l,(11.3*s,-16,0),rel(Rt,R),[C(-3.5,-3.5,-3.5,7,18,7,BRA+':0,9'),C(-4,-4,-4,8,9,8,'camisa6'),C(-3,13,-3,6,5,6,PELE),C(-3.6,8,-3.6,7,11,7,'pele3')],
            [cortina('ct'+l,(0,5,1),R,6,11 if s<0 else 8,12,'pele1'),cortina('cm'+l,(0,0,1),R,7,9,6,'camisa3'),*fs])
    corpo=P('corpo',(0,2,0),euler(Rt),[C(-7.5,-19,-4,15,20,8,'fundo'),C(-8,-19.5,-4.5,16,21,9,'camisa8ff'),C(-8.6,-20,-5,17,17,10,'camisa3'),C(-8.4,-1,-4.9,17,8,10,'calca1')],[cab,braco('d',-1),braco('e',1)])
    rs={'parado':((-7,4,1.5),(9,-4,-1.5)),'andando':((-27,0,1),(25,0,-1)),'ataque':((-22,0,4),(20,0,-4))}[pose]
    p=lambda n,s,r:perna(n,4.2*s,2,0,r,7,20,7,PER,C(-4,1,-4,8,17,8,'calca6'),C(-4,17,-4.5,8,3,9,PE))
    return dict(tam=(256,128),p=[corpo,p('perna_d',-1,rs[0]),p('perna_e',1,rs[1])])
# ---- K
def k(pose='parado'):
    """metade inteira, metade derretida: do rosto ao pé, que arrasta numa poça"""
    at=pose=='ataque'; an=pose=='andando'; Rt=gerar.rot({'parado':(4,0,6),'andando':(10,0,9),'ataque':(12,24,3)}[pose]); Rc=gerar.rot({'parado':(3,0,5),'andando':(4,0,8),'ataque':(0,8,2)}[pose])
    enf=[('frente',2,6,3,2,OLHO),('frente',9,5,4,2,OLHO),('esq',0,5,2,2,OLHO),('frente',8,3,4,2,SOMBRA),('frente',3,10,6,2,'#24351a')]
    cab=P('cabeca',(0,-19,-1),rel(Rt,Rc),fatias('kc',CAB,13,13,13,enf,[(5,0,0),(2,1,0),(2,2,1),(2,3,2),(2,5,3)],(-6.5,-13,-7))+[C(0,1.5,-7.6,7,11,14,'pele1'),C(3.5,3,-7.8,4,12,13,'pele3'),C(4,-6,-3,4,16,10,'pele3')],
        [fio('q1',(2.2,3,-7),Rc,14,3),fio('q2',(5.6,5,-6.5),Rc,8,2),fio('q3',(6.5,3,0),Rc,14,3),fio('q4',(6.8,4,4.5),Rc,8,2)])
    bd=mao('braco_d',(-11.3,-16,0),Rt,{'parado':(-.03,.05,-1),'andando':(-.03,-.06,-1),'ataque':(-.35,.5,.6)}[pose],7,23,7,BRA,frente=(0,-1,0))
    # o braço derretido escorregou do ombro e pende até perto do chão; no ataque vira chicote mole
    d1,d2={'parado':((.22,1,-.30),(.03,1,-.12)),'andando':((.22,1,-.1),(.05,1,.22)),'ataque':((.05,-.12,-1),(-.10,.18,-1))}[pose]; fr=(0,-1,0) if at else (0,0,-1); R1,R2=eixo(d1,fr),eixo(d2,fr); dd=(0,1,0) if not at else (-.12,.30,-1)
    dedos=[fio(f'de{i}',(x,10,z),R2,L,w,'pele',dd if not at else (x*.10-.1,.22+z*.06,-1)) for i,(x,z,L,w) in enumerate(((-1.6,-1,8 if not at else 20,3),(1.5,.6,5 if not at else 14,3),(0,1.6,3 if not at else 6,2)))]
    extra=[cortina('ck1',(0,3,0),R1,6,12,9,'pele1')] if at else [fio('fk1',(3,5,0),R1,8,2,'camisa')]
    ex2=[cortina('ck2',(0,0,0),R2,5,9,10,'pele1')] if at else []
    be=P('braco_e',(11.5,-10.5,0),rel(Rt,R1),[C(-3.5,-4,-3.5,7,14,7,PELE),C(-4,-5,-4,8,12,8,'camisa3'),C(-3.8,1,-3.8,8,13,8,'pele3')],[P('ante_e',(0,9,0),rel(R1,R2),[C(-2.5,-1,-2.5,5,12,5,'pele_esc0'),C(-3,-1,-3,6,13,6,'pele3')],dedos+ex2),*extra])
    tr=fatias('kt',CAMISA,16,19,9,[],[(7,0,0),(2,1,0),(2,2,1),(2,4,1),(3,6,2)],(-8,-19.5,-4.5))
    corpo=P('corpo',(0,2,0),euler(Rt),[C(-7.5,-18,-4,15,20,8,'fundo'),*tr,C(-1,-14,-5.2,10,24,11,'camisa3f'),C(-8,-2,-4.5,9,5,9,'p:zumbi:0,16,4,12,4:0,3~topo'),C(0,0,-4.9,9,11,10,'calca1')],[cab,bd,be,fio('fc1',(8.5,-1,-3),Rt,13,3,'camisa'),fio('fc2',(6,2,4.5),Rt,9,2,'camisa')])
    rs={'parado':(-4,4,2),'andando':(-26,0,1),'ataque':(-22,0,4)}[pose]; px,pz={'parado':(8,3),'andando':(8.5,13),'ataque':(9,9)}[pose]
    # perna derretida: afina no joelho, engrossa no pé e se espalha; o sapato afunda
    jo=np.array([5.5,13.,pz*.30-1]); qu=np.array([4.8,3.,0]); pe=np.array([px,20.5,pz]); A=eixo(jo-qu,(0,0,-1)); B=eixo(pe-jo,(0,0,-1))
    pm=[P('melt_coxa',tuple(qu),euler(A),[C(-3.5,-1,-3.5,7,12,7,'calca_esc0'),C(-4,0,-4,8,15,8,'calca6')]),P('melt_canela',tuple(jo),euler(B),[C(-2.5,-2,-2.5,5,10,5,'calca_esc0'),C(-3.2,-1,-3.2,6,9,6,'calca3')]),
        P('poca_pe',(px,0,pz),(0,0,0),[C(-11,23,-9,22,1,20,'poca_calca'),C(-5,21,-5,10,3,9,'calca_esc3'),C(-3.8,18,-3.8,8,5,7,'calca_esc3'),C(-3.5,19.5,-9,7,3,6,PE)]),P('poca_v',(px+4,-.1,pz-7),(0,0,0),[C(-5,23,-4,10,1,8,'poca_pele')])]
    return dict(tam=(256,256),p=[corpo,perna('perna_d',-4.3,2,0,rs,7,20,7,PER),*pm])
# ---- L
def l(pose='parado'):
    """quase desabando: a cabeça escorre pelos ombros, o tronco cede e abre, joelhos e pés fundem no chão"""
    at=pose=='ataque'; an=pose=='andando'; Rt=gerar.rot({'parado':(2,0,-5),'andando':(9,0,-7),'ataque':(14,0,0)}[pose]); Rc=gerar.rot({'parado':(6,0,7),'andando':(6,0,9),'ataque':(-6,0,-6)}[pose]); ab=2 if at else 0
    enf=[('frente',3,4,3,2,OLHO),('frente',10,6,4,2,OLHO),('esq',0,6,2,2,OLHO),('frente',10,4,3,2,SOMBRA)]
    cab=P('cabeca',(0,-14,-2.5),rel(Rt,Rc),fatias('lc','p:zumbi:0,0,8,8,8:0,6',14,10,13,enf,[(2,3,1),(2,1,1),(5,0,1),(2,1,1),(3,3,1)],(-7,-13,-7))+[C(-5.5,-4,-6.2,11,6+ab,11,'boca'),C(-7,0+ab,-8,14,4,12,PELE),C(-7.5,-.5+ab,-8.6,15,12,14,'pele3'),C(-9,-4,-4,18,13,11,'pele3'),C(-10.5,1,-3,21,10,9,'pele1')],
        [fio('q1',(-4.5,3+ab,-7.6),Rc,11,3),fio('q2',(0,3+ab,-7.8),Rc,17,4),fio('q3',(4.8,2+ab,-7),Rc,8,2),fio('m2',(2.5,-4,-6.7),Rc,4+ab,1),fio('o1',(-9,3,1),Rc,12,3),fio('o2',(9.5,4,1),Rc,9,3)])
    def braco(n,s):
        d1,d2={'parado':((.08*s,.10 if s<0 else .28,-1),(.02*s,.62 if s<0 else .95,-.8)),'andando':((.08*s,.02 if s<0 else .30,-1),(.02*s,.5 if s<0 else .85,-.85)),'ataque':((.32*s,-.55,-.8),(.06*s,-.10,-1))}[pose]; R1,R2=eixo(d1,(0,-1,0)),eixo(d2,(0,-1,0))
        ds=[fio(f'd{n}{i}',(x,9.5,z),R2,L,w) for i,(x,z,L,w) in enumerate(((-1.8,-1.2,11,3),(1.6,.5,7,3),(0,1.8,15 if s<0 and at else 5,2)))]
        return P('braco_'+n,(10.5*s,-11,0),rel(Rt,R1),[C(-3,-4,-3,6,14,6,PELE),C(-3.6,-5,-3.6,7,12,7,'camisa3')],[cortina('c1'+n,(0,1,1.5),R1,5,11,9,'camisa1'),P('ante_'+n,(0,9,0),rel(R1,R2),[C(-2.5,-2,-2.5,5,12,5,'pele_esc0'),C(-3,-2,-3,6,14,6,'pele3')],ds+([cortina('c2'+n,(0,1,0),R2,5,12 if at else 9,10,'pele1')] ))])
    # tronco: a barriga cedeu e abriu um buraco de lado a lado; o que sobrou são fios
    y0=-14.5; tron=fatias('lt',CAMISA,17,9,9,[],[(2,3,3),(3,1,2),(7,0,1),(3,1,2),(2,3,3)],(-8.5,y0,-4.5))
    col=[C(-8.5,-5,-4,4,9,8,'camisa_esc0'),C(3.5,-4,-4,5,8,8,'camisa_esc0'),C(-1.8,-6,-1.8,3,10,3,'pele_esc0'),C(-9,-9,-5.2,18,13,10,'camisa1'),C(-8,1.5,-4.5,16,5,9,'p:zumbi:0,16,4,12,4:0,3~topo'),C(-8.6,2,-5,17,8,10,'calca1')]
    corpo=P('corpo',(0,4,0),euler(Rt),tron+col,[cab,braco('d',-1),braco('e',1),fio('fb1',(-3.2,-5.5,-3.8),Rt,8,2,'camisa'),fio('fb2',(1.6,-5.5,-3.8),Rt,6,2,'camisa')])
    ps=[]
    for n,s in(('d',-1),('e',1)):
        z={'parado':-2.*s,'andando':9.*s,'ataque':-7.*-s}[pose]; x=8.*s; qu=np.array([4.4*s,7.,1 if an else 0]); jo=np.array([6.4*s,14.5,z*.55-3.5]); pe=np.array([x,20.5,z+.5]); A,B=eixo(jo-qu,(0,0,-1)),eixo(pe-jo,(0,0,-1))
        ps+=[P('melt_c'+n,tuple(qu),euler(A),[C(-3.5,-2,-3.5,7,12,7,'calca_esc0'),C(-4,-1,-4,8,15,8,'calca3')]),P('melt_p'+n,tuple(jo),euler(B),[C(-3,-2,-3,6,9,6,'calca_esc0'),C(-3.7,-2,-3.7,7,9,7,'calca3')]),
             P('poca_'+n,(x,0,z+.5),(0,18*s,0),[C(-10,23,-10,20,1,20,'poca_calca'),C(-5,21.5,-4.5,10,2,9,'calca_esc3'),C(-3.5,20.5,-9.5,7,3,7,PE)])]
    ps.append(P('poca_g',(-2,-.1,-13),(0,0,0),[C(-6,23,-4,12,1,8,'poca_pele')])); ps.append(P('perna_chao',(8,23,0),(0,0,0),[C(-.5,0,-.5,1,1,1,'calca_esc0')]))
    return dict(tam=(256,256),p=[corpo,*ps])
