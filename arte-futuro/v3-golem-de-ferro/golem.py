"""Golem de Ferro Mutante, 3 versões novas para comparar com o D1: E Punhão, F Quatro Apoios, G Muralha.
Formas do zero, pele pintada pixel a pixel com as cores do golem do jogo. Só o corpo muda. x negativo = lado direito dele; chão em y=24."""
from comum import *
BEGE,CLARO,CINZA,BRANCO,MARROM,ESC,FUNDO_='#d2b9a5','#dfd0c6','#c2c9c6','#e3dcd7','#b18f7a','#80655a','#5b4334'
V1,V2,AM='#72a02f','#588528','#f3ca12'
def riscos(m,w,h,rng,tons,q):
    for _ in range(int(w*h*q)):                     # riscos deitados de ferro, como na pele do jogo
        l=rng.randrange(3,8); x=rng.randrange(-3,w); y=rng.randrange(h); m[y,max(0,x):max(0,x+l)]=cor(rng.choice(tons))
def vinha(m,w,h,rng,x,y0=0,y1=None,flor=3):
    y=y0; y1=y1 or h; k=0
    while y<y1:
        m[y,min(w-1,max(0,x))]=cor(V1 if k%3 else V2); k+=1; p=rng.random()
        if p<.30:
            s=rng.choice((-1,1)); x=min(w-2,max(1,x+s)); m[y,x]=cor(V2)
        if p>.80:                                    # raminho para o lado
            s=rng.choice((-1,1))
            for i in range(1,rng.randrange(2,5)):
                if 0<=x+s*i<w: m[min(h-1,y+i//2),x+s*i]=cor(V1 if i%2 else V2)
        if k%8==flor and 0<x<w-1: m[y,x+(1 if k%2 else 0)]=cor(AM)
        y+=1
def pele(tipo,vin=()):
    """tipo: corpo (moldura marrom), braco (mais branco, com vincos), perna (sola marrom). vin: (face, posição de 0 a 1, começo, fim)"""
    nome='fe_'+tipo+'_'+repr(vin)
    def f(face,w,h,rng):
        m=np.zeros((h,w,3)); yy,xx=np.mgrid[0:h,0:w]; lado=face not in('cima','baixo')
        m[:]=cor(CLARO if tipo in('braco','punho') else BEGE)
        riscos(m,w,h,rng,(CINZA,BRANCO,CLARO,CINZA) if tipo in('braco','punho') else (CINZA,CLARO,CINZA,BRANCO,'#c8aa93'),.13)
        if tipo in('braco','punho') and lado:
            for y in range(6,h-1,8):                 # vincos ondulados do braço do jogo
                o=rng.randrange(6)
                for x in range(w): Y=min(h-1,y+(1 if (x+o)%6<3 else 0)); m[Y,x]=cor(MARROM)
        if tipo=='corpo':
            if lado: b=(xx==0)|(xx==w-1)|(yy==h-1); m[b]=cor(MARROM); m[((xx<2)|(xx>w-3))&((yy<2)|(yy>h-3))]=cor(ESC)
            else: b=(xx<1)|(xx>w-2)|(yy<1)|(yy>h-2); m[b]=cor(MARROM)
        if tipo=='perna' and lado: m[h-2:]=cor(ESC); m[h-1]=cor(FUNDO_)
        if tipo=='ombro' and lado: m[0]=cor(ESC); m[1]=cor(MARROM)
        if tipo in('ombro',) and face=='cima': m[:]=cor(MARROM); m[1:-1,1:-1]=cor(BEGE); riscos(m[1:-1,1:-1],w-2,h-2,rng,(CINZA,CLARO),.12)
        if face=='baixo' and tipo not in('corpo','braco','punho'): m[:]=cor(MARROM)
        if face=='baixo' and tipo=='punho':              # nós dos dedos: três sulcos
            for i in(1,2,3): m[:,round(i*w/4)-(1 if i>1 else 0)]=cor(MARROM)
        for v in vin:
            if v[0]==face: vinha(m,w,h,rng,int(v[1]*w),int(v[2]*h),max(1,int(v[3]*h)))
        if lado: m*=(1.03-.12*yy/max(1,h-1))[...,None]
        m*=gerar.LUZ[face]**.45*(1+np.array([[rng.uniform(-.018,.018) for _ in range(w)] for _ in range(h)])[...,None])
        return np.dstack([np.clip(m,0,255),np.full((h,w),255.)])
    DESENHO[nome]=f; return nome
def _cabeca(face,w,h,rng):
    """a cabeça do jogo refeita em 12 x 15 (ou maior): touca de ferro clara em cima, faixa bege, sobrancelha única"""
    m=np.zeros((h,w,3))+cor('#cfcfcf'); yy,xx=np.mgrid[0:h,0:w]
    if face in('cima','baixo'):
        m[:]=cor('#e8e8e8' if face=='cima' else MARROM)
        if face=='cima':
            for x in(w//3,w-1-w//3): m[1:h-2,x]=cor('#bdbdbd')
    else:
        for y in range(h): m[y]=cor('#dcdcdc') if y<3 else cor('#cbcbcb')
        for _ in range(w*h//16): x,y=rng.randrange(w),rng.randrange(h); m[y,x:x+3]=m[y,x:x+3]*.96
        c=int(h*.36)                                 # onde começa o rosto
        for x in range(w):
            if face=='frente': lim=c-1
            elif face=='tras': lim=h-4
            else: q=x if face=='esq' else w-1-x; lim=min(h-4,c-1+max(0,q-2)*3//2)
            m[lim:,x]=cor(BEGE); m[min(h-1,lim+2):,x]=cor(CLARO)
            if lim<h: m[lim,x]=cor(MARROM)
        m[h-1]=m[h-1]*.93
        if face=='tras':
            for x in(w//3,w-1-w//3): m[2:h//2,x]=cor('#a9a9a9')
        if face=='frente': m[c+1]=cor(FUNDO_)*.8
        if face in('dir','esq'): m[c+1,(-1 if face=='dir' else 0)]=cor(FUNDO_)*.8
    m*=gerar.LUZ[face]**.5*(1+np.array([[rng.uniform(-.012,.012) for _ in range(w)] for _ in range(h)])[...,None])
    return np.dstack([np.clip(m,0,255),np.full((h,w),255.)])
DESENHO['cabeca']=_cabeca
def _nariz(face,w,h,rng):
    m=np.zeros((h,w,3))+cor('#8d7b72'); m[:, :]*=np.linspace(1.08,.86,h)[:,None,None]
    if face in('dir','esq'): m*=.8
    if face=='baixo': m*=.6
    return np.dstack([np.clip(m,0,255),np.full((h,w),255.)])
DESENHO['nariz']=_nariz
# ---- árvore em coordenadas do mundo, convertida depois em pai e filho
def N(n,p,R,cx,*f): return dict(n=n,p=np.array(p,float),R=R,c=list(cx),f=[k for k in f if k])
def conv(k,pp=np.zeros(3),pR=I): return P(k['n'],tuple(pR.T@(k['p']-pp)),euler(pR.T@k['R']),k['c'],[conv(q,k['p'],k['R']) for q in k['f']])
R_=lambda x=0,y=0,z=0:gerar.rot((x,y,z))
def loc(k,v): return k['p']+k['R']@np.array(v,float)
def ik(o,a,l1,l2,dica):
    """cotovelo entre o ombro o e a mão a, dobrado para o lado da dica"""
    o,a=np.array(o,float),np.array(a,float); v=a-o; d=min(np.linalg.norm(v),l1+l2-.01); u=v/np.linalg.norm(v); t=(l1*l1-l2*l2+d*d)/(2*d); s=np.sqrt(max(0,l1*l1-t*t)); q=np.array(dica,float); q=uni(q-u*(q@u)); return o+u*t+q*s
def cabeca(p,R,w=12,h=15):
    """p = nuca/base do queixo; a cabeça fica para cima e um pouco para a frente"""
    c=int(h*.36); e=w//4; en=[]; y=c+2
    xs=((1+(w-12)//2,1),(w-1-(w-12)//2-e,0))
    for x,ld in xs: en+=[('frente',x,y,e,e,'#1d0a10'),('frente',x+(e-1 if ld else 0),y+1,1,e-1,'#b01434','brilho')]
    return N('cabeca',p,R,[C(-w/2,-h,-w*.62,w,h,w,'cabeca',*en),C(-1.5,-h+y+e-1,-w*.62-3,3,6,3,'nariz')])
def perna_(n,x,z,topo,w,d,sola=24,rx=0,vin=(),frente=0):
    h=int(sola-topo); return N('perna_'+n,(x,topo,z),R_(rx,0,0),[C(-w/2,0,-d/2,w,h,d,pele('perna',vin))])
def seg(n,a,b,w,d,mat,f=(0,0,-1),mais=0,ini=0,filhos=()):
    """tronco de braço de a até b"""
    v=np.array(b,float)-np.array(a,float); L=int(round(np.linalg.norm(v)+mais+ini)); return N(n,a,eixo(v,f),[C(-w/2,-ini,-d/2,w,L,d,mat)],*filhos)
def dedos(w,h,prof,y,z,n=4):
    """dedos fechados na frente do punho, separados por vãos de 1 pixel"""
    l=(w-(n-1))//n; s=(w-(l*n+n-1))/2; return [C(-w/2+s+i*(l+1),y,z-prof,l,h,prof,pele('braco')) for i in range(n)]
# ================= E: PUNHÃO
def e(pose='parado'):
    """um braço só não parou de crescer: do ombro ao punho ele fica cada vez maior, e o corpo se apoia nele"""
    at=pose=='ataque'
    T=N('corpo',(0,1,0),R_(6,-10 if not at else 26,-5 if not at else 3) if not at else R_(16,24,0),[C(-12,-23,-7,24,17,14,pele('corpo',(('frente',.72,0,1),('frente',.86,.0,.6),('tras',.3,0,.9),('cima',.8,0,1)))),C(-8,-7,-5,16,7,10,pele('liso',(('frente',.6,0,.8),)))])
    cab=cabeca(loc(T,(1.5,-22,-3)),R_(5,0,0),12,15)
    # braço enorme
    om=loc(T,(-17,-17,0)); pun=np.array((-24,7,-7.)) if not at else np.array((-13,-14,-47.))
    l1,l2=(np.linalg.norm(pun-om)/2+.1,)*2 if not at else (17,18)
    co=ik(om,pun,l1,l2,(-.4,0,1) if not at else (-1,.3,0)); f=(0,0,-1) if not at else (0,-1,0)
    Rp=R_(0,-12,0) if not at else eixo((0.12,0.05,-1),(0,-1,0))
    if at: pun=np.array(pun)
    pu=N('punho',pun,Rp,[C(-11,-4,-10,22,21,20,pele('punho'))]+([*[C(-11+i*5.67,6,-14,5,11,5,pele('braco')) for i in range(4)],C(10,3,-12,4,6,11,pele('braco'))]))
    an=seg('ante_d',co,pun,17,17,pele('braco'),f,mais=1,ini=4,filhos=(pu,))
    br=seg('braco_d',om,co,14,14,pele('braco'),f,mais=0,ini=3,filhos=(an,))
    br['f'].append(N('ombro_d',om,R_(6,-10,0) if not at else T['R'],[C(-10,-9,-9,18,14,18,pele('ombro'))]))
    # braço comum
    oe=loc(T,(15,-20,0)); me=oe+(np.array((3.5,30,-3.)) if not at else np.array((7,24,17.)))
    bl=seg('braco_e',oe,me,6,8,pele('braco',(('esq',.5,0,.8),('frente',.6,0,.5),('cima',.5,0,1))),ini=3)
    T['f']=[cab,br,bl]
    q=lambda n,x,z,rx=0,v=():perna_(n,x,z,0,10,11,24,rx,v)
    return dict(tam=(128,128),p=[conv(T),conv(q('d',-6.5,2 if not at else 7,0)),conv(q('e',6.5,0 if not at else -6,0,(('frente',.5,0,.9),('esq',.4,.1,.8))))])
# ================= F: QUATRO APOIOS
def f(pose='parado'):
    """os braços cresceram tanto que viraram pernas da frente: anda sobre os punhos"""
    at=pose=='ataque'
    if at: T=N('corpo',(0,8,10),R_(8,0,0),[])
    else: T=N('corpo',(0,7,13),R_(40,0,0),[])
    T['c']=[C(-14,-33,-9,28,20,19,pele('corpo',(('frente',.3,0,1),('tras',.3,0,1),('tras',.62,0,.75),('cima',.3,0,1),('dir',.5,0,.7)))),C(-9,-14,-7,18,15,14,pele('liso',(('tras',.5,0,.8),)))]
    cab=cabeca(loc(T,(0,-27 if not at else -31,-7 if not at else -4)),R_(6,0,0) if not at else R_(-6,0,0),14,17)
    fs=[cab]
    for s,l in((-1,'d'),(1,'e')):
        om=loc(T,(18.5*s,-26,0)); vv=(('esq',.5,0,.9),('frente',.6,0,.6),('cima',.5,0,1)) if s>0 else ()
        if not at:
            pu_=np.array((21*s,14,-15+(3 if s>0 else -2))); co=ik(om,pu_,*[np.linalg.norm(pu_-om)/2+.25]*2,(s*.3,0,1)); fr=(0,0,-1); Rp=R_(0,-s*6,0)
        else:
            pu_=np.array((23*s,-50,-13.)); co=ik(om,pu_,16,17,(s,0,-.3)); fr=(0,0,-1); Rp=eixo((-.1*s,-.8,-.6),(0,.6,-.8))
        pu=N('punho_'+l,pu_,Rp,[C(-8,-3,-8,16,13,16,pele('punho')),*[C(-8+i*4.33,3,-11,3,7,4,pele('braco')) for i in range(4)]])
        an=seg('ante_'+l,co,pu_,14,14,pele('braco',vv[:1]),fr,ini=3,filhos=(pu,))
        br=seg('braco_'+l,om,co,12,13,pele('braco'),fr,ini=2,filhos=(an,))
        br['f'].append(N('ombro_'+l,om,T['R']@R_(0,0,s*5),[C(-7,-8,-8,14,13,16,pele('ombro',vv))])); fs.append(br)
    T['f']=fs
    return dict(tam=(128,128),p=[conv(T),conv(perna_('d',-8.5,14 if not at else 13,9 if at else 6,10,12)),conv(perna_('e',8.5,16 if not at else 7,9 if at else 6,10,12,vin=(('frente',.5,0,.9),('esq',.5,0,.8))))])
# ================= G: MURALHA
def g(pose='parado'):
    """os antebraços achataram e cresceram até o chão: juntos, fecham como uma muralha"""
    at=pose=='ataque'
    T=N('corpo',(0,5,2 if not at else 6),R_(5 if not at else 20,0,0),[C(-12,-24,-7,24,18,14,pele('corpo',(('frente',.28,0,1),('frente',.45,0,.7),('tras',.35,0,.9),('tras',.7,.0,.7),('cima',.25,0,1)))),C(-8,-7,-5,16,8,10,pele('liso',(('frente',.4,0,.8),)))])
    cab=cabeca(loc(T,(0,-23,-2)),R_(4,0,0),12,15); fs=[cab]
    for s,l in((-1,'d'),(1,'e')):
        om=loc(T,(15*s,-19,0))
        if not at: ce=np.array((20*s,-12,-13.)); Rp=R_(-3,s*32,0)
        else: ce=np.array((9.6*s,-13,-20.)); Rp=R_(8,0,0)
        v=(('frente',.55,0,.75),('frente',.8,0,.45),('esq',.5,0,.6),('cima',.6,0,1)) if s>0 else ()
        pl=N('placa_'+l,ce,Rp,[C(-9.5,-3,-4,19,28,8,pele('braco',v)),*[C(-9.5+i*5,25,-4.5,4,11,8,pele('braco')) for i in range(4)],C(-6,-2,4,12,16,4,pele('braco'))])
        alvo=ce+Rp@np.array((0,4,5.)); br=seg('braco_'+l,om,alvo,11,11,pele('braco'),(0,-1,0) if at else (0,0,-1),ini=2,mais=1,filhos=(pl,))
        br['f'].append(N('ombro_'+l,om,T['R']@R_(0,0,s*5),[C(-6,-7,-7,12,12,14,pele('ombro',(('cima',.5,0,1),('esq',.5,0,1)) if s>0 else ()))])); fs.append(br)
    T['f']=fs
    return dict(tam=(128,128),p=[conv(T),conv(perna_('d',-6.5,3 if not at else 12,5,10,11)),conv(perna_('e',6.5,1 if not at else -1,5,10,11,vin=(('frente',.5,0,.9),('esq',.4,.1,.8))))])
