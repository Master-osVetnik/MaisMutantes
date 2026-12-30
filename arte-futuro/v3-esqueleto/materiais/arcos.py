"""Esqueleto Mutante A (Braço-Arco) com o arco de outro material. Corpo, pose e pele: os da A2, sem redesenhar; só o arco muda.
arco('D'|'E'|'F'|'G'|'H', pose): D madeira-raiz, E ametista, F cobre oxidado, G ardósia com redstone, H sculk.
Texturas pintadas aqui, pixel por pixel; nada é copiado. Pixels do tamanho normal."""
import os,sys
AQUI_M=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True; sys.path.insert(0,AQUI_M+'/..')
from esqueleto_a import *
from esqueleto_a import a as _a2
NOMES={'D':'D, Madeira-raiz','E':'E, Ametista','F':'F, Cobre oxidado','G':'G, Ardósia e redstone','H':'H, Sculk'}
OSSO=COR['2']['osso']
# ------------------------------------------------------------------ texturas
BRI={}                                             # material -> cores que brilham no escuro
def tela(R,f,brilha=()):
    """f(face,w,h,rng) devolve índices na rampa R (inteiros) ou cores prontas (-1 em idx = usa cor)"""
    def g(face,w,h,rng):
        idx=np.clip(np.array(f(face,w,h,rng)),0,len(R)-1).astype(int).reshape(h,w); t=np.zeros((h,w,4)); t[...,3]=255; t[...,:3]=np.array(R)[idx]
        k=np.zeros((h,w),bool)
        for b in brilha: k|=(t[...,:3]==cor(b)).all(-1)
        q=t[...,:3]*gerar.LUZ[face]**.6*(1+np.array([[rng.uniform(-.02,.02) for _ in range(w)] for _ in range(h)])[...,None]); t[...,:3]=np.where(k[...,None],t[...,:3],np.clip(q,0,250)); return t
    return g
def mat(n,R,f,brilha=()): DESENHO[n]=tela(rampa(*R),f,brilha); BRI[n]=[cor(b) for b in brilha]
def vazio(h,w,v=0): return [[v]*w for _ in range(h)]
def f_madeira(claro=0,musgo=.0):
    def f(face,w,h,rng):
        a=vazio(h,w); col=[rng.choice((1,1,2,2,3)) for _ in range(w)]
        if w>3: col[0]=col[-1]=3
        for x in range(w):
            y=0
            while y<h:                             # casca: sulcos compridos que escorregam para o lado
                l=rng.randrange(3,8); v=col[x]+rng.choice((-1,0,0,1))-claro
                for j in range(y,min(h,y+l)): a[j][x]=max(0,min(4,v))
                y+=l
        for _ in range(w*h//30):                   # sulco fundo
            x,y=rng.randrange(w),rng.randrange(h)
            for j in range(y,min(h,y+rng.randrange(2,6))): a[j][x]=4
        if w>3 and h>8 and face in('frente','dir','esq'):          # nó da madeira
            y=rng.randrange(2,h-4); x=rng.randrange(0,w-2)
            for dx,dy,v in((0,0,1),(1,0,0),(2,0,1),(0,1,0),(1,1,4),(2,1,0),(0,2,1),(1,2,0),(2,2,1)): a[y+dy][x+dx]=v
        for _ in range(int(w*h*musgo)):
            x,y=rng.randrange(w),rng.randrange(h)
            for dx in range(rng.randrange(1,4)):
                if x+dx<w: a[y][x+dx]=rng.choice((5,5,6))
        return a
    return f
MAD=('#8d6034','#6d4626','#50311b','#382113','#21130b','#6f8a3a','#4d6428')
mat('mad',MAD,f_madeira(0,.012)); mat('madc',('#a87a47','#8d6034','#6d4626','#50311b','#382113'),f_madeira(0)); mat('madt',MAD,f_madeira(-1,.03))
def f_cristal(brilho):
    def f(face,w,h,rng):                           # facetas grandes e chapadas, com uma aresta clara: nada de granulado
        a=vazio(h,w); k={'frente':1,'cima':0,'dir':3,'esq':2,'tras':3,'baixo':4}[face]; c=rng.randrange(2,6)
        for y in range(h):
            for x in range(w):
                v=k+(1 if (y+x*2+c)%13>8 else 0)
                if x==0 and w>1 and face in('frente','esq','dir'): v=k-1
                if (y-x+c)%17==0 and w>2: v=0
                a[y][x]=max(0,min(4,v))
        if brilho and w>1:
            for _ in range(max(1,w*h//40)): a[rng.randrange(h)][rng.randrange(w)]=5
        return a
    return f
AME=('#f7dcff','#d6a4f6','#b07be6','#8450c8','#5a2f98','#ffeaff')
mat('ame',AME,f_cristal(1),('#ffeaff',)); mat('amec',('#fff2ff','#f0c8ff','#d9a2fa','#b57fe8','#8d58cc','#ffeaff'),f_cristal(1),('#ffeaff','#fff2ff')); mat('amee',('#a878d6','#7d4fb4','#5f3796','#47267a','#32185c','#ffeaff'),f_cristal(0))
def f_cobre(ox):
    """ox 0 a 1: quanto já esverdeou. 0-3 cobre, 4-7 verdete"""
    def f(face,w,h,rng):
        a=vazio(h,w); mm=[[rng.random() for _ in range(w//2+2)] for _ in range(h//2+2)]
        for y in range(h):
            for x in range(w):
                m=(mm[y//2][x//2]+mm[(y+1)//2][(x+1)//2])/2; verde=m<ox*.62+.18*(ox>.4); b=2 if y==h-1 or x in(0,w-1) else 0 if y==0 else 1
                if rng.random()<.12: b=min(3,b+1)
                a[y][x]=(4 if verde else 0)+b
        if w>5 and h>5 and face not in('cima','baixo'):
            for x in(1,w-2): a[h-3][x]=(4 if ox>.5 else 0)+3   # covinhas da crosta
        return a
    return f
COB=('#f0a071','#d27b50','#a85a38','#6e3622','#8fdcb8','#5fb794','#418a70','#28594b')
for i,o in enumerate((.18,.5,.8,1.05)): mat(f'cob{i}',COB,f_cobre(o))
mat('cobf',('#f0a071','#d27b50'),lambda face,w,h,rng:[[y%3//2]*w for y in range(h)])
def f_ardosia(ver):
    def f(face,w,h,rng):
        a=vazio(h,w)
        for y in range(h):
            v=rng.choice((1,2,2)); x=0
            while x<w:                             # camadas deitadas, como a ardósia do fundo do mundo
                l=rng.randrange(2,6); u=max(0,min(4,v+rng.choice((-1,0,0,1))))
                for i in range(x,min(w,x+l)): a[y][i]=u
                x+=l
        for i in range(w): a[h-1][i]=4; a[0][i]=max(0,a[0][i]-1)
        if ver and w>3 and h>3:
            for _ in range(max(1,round(w*h*ver/6))):               # pepitas de minério, em cruzinha
                x,y=rng.randrange(1,w-1),rng.randrange(1,h-1); a[y][x]=6
                for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
                    if rng.random()<.6: a[y+dy][x+dx]=5
        return a
    return f
ARD=('#74747c','#5b5b62','#47474e','#35353b','#222227','#d81414','#ff5a48')
mat('ard',ARD,f_ardosia(.16),('#d81414','#ff5a48')); mat('ardl',ARD,f_ardosia(0))
mat('red',('#ff2a1c','#ff6a52','#d81414'),lambda face,w,h,rng:[[rng.choice((0,0,1,2)) for _ in range(w)] for _ in range(h)],('#ff2a1c','#ff6a52','#d81414'))
def f_sculk(pt):
    def f(face,w,h,rng):
        a=[[rng.choice((2,2,2,2,2,3,1)) for _ in range(w)] for _ in range(h)]
        for _ in range(w*h//22):                   # veias enroladas
            x,y=rng.randrange(w),rng.randrange(h)
            for _ in range(4):
                a[y][x]=0; dx,dy=rng.choice(((1,0),(-1,0),(0,1),(0,-1))); x=max(0,min(w-1,x+dx)); y=max(0,min(h-1,y+dy))
        for _ in range(int(w*h*pt+rng.random())):
            x,y=rng.randrange(w),rng.randrange(h); a[y][x]=5
            if x+1<w: a[y][x+1]=4
        return a
    return f
SCU=('#146070','#0c3b49','#082a36','#051b24','#1aa6b8','#4ff2f5')
mat('scu',SCU,f_sculk(.05),('#1aa6b8','#4ff2f5')); mat('scun',SCU,f_sculk(.02),('#1aa6b8','#4ff2f5'))
mat('scup',('#4ff2f5','#1aa6b8','#0c3b49'),lambda face,w,h,rng:[[0 if y>=h-2 else 1 if y>=h-3 else 2]*w for y in range(h)] if face not in('cima','baixo') else vazio(h,w),('#1aa6b8','#4ff2f5'))
def fio_luz(n,c): mat(n,(c,),lambda f,w,h,r:vazio(h,w),(c,))
def fio_op(n,c1,c2,p=4): mat(n,(c1,c2),lambda f,w,h,r:[[1 if y%p==0 else 0]*w for y in range(h)])
fio_op('fioD','#f4f4f0','#c9ccca',5); fio_luz('fioE','#f0b8ff'); fio_op('fioF','#e08a58','#8a452a',3); fio_luz('fioG','#ff3524'); fio_luz('fioH','#4ff2f5')
def emenda(n,m):
    """metade de baixo do úmero: o osso some debaixo do material, com beirada irregular"""
    def f(face,w,h,rng):
        o=DESENHO['e2haste'](face,w,h,rng); t=DESENHO[m](face,w,h,rng)
        if face=='cima': return o
        if face=='baixo': return t
        for x in range(w):
            c=rng.randrange(1,max(2,h-3)); o[c:,x]=t[c:,x]
            if c>0 and rng.random()<.8: o[c-1,x,:3]=cor('#4b4b4a')          # sombra do material sobre o osso
        return o
    DESENHO[n]=f; BRI[n]=BRI[m]
def lasca_osso(n,m):
    """osso do antebraço partido: inteiro perto do cotovelo, comido pelo material na ponta"""
    def f(face,w,h,rng):
        o=DESENHO['e2haste'](face,w,h,rng); t=DESENHO[m](face,w,h,rng)
        if face=='cima': return o
        if face=='baixo': return t
        c=max(1,round(h*.72))
        for x in range(w):
            k=min(h,max(1,c+(-4,1,-2)[x%3])); o[k:,x]=t[k:,x]; o[k-1,x,:3]=cor('#82827f')
        return o
    DESENHO[n]=f; BRI[n]=BRI[m]
for v,m in dict(D='mad',E='ame',F='cob1',G='ard',H='scu').items(): emenda('em'+v,m); lasca_osso('la'+v,m)
def pronto_m(nome,m):
    """como pronto(), e passa para a camada de brilho só os pixels acesos"""
    m,T,B=pronto(nome,m)
    for c in gerar.caixas(m['p']):
        for f in gerar.FACES:
            x,y,l,a=gerar.ret(f,*c['uv'],*c['t']); t=T[y:y+a,x:x+l]
            for q in BRI.get(c['m'],()): k=(t[...,:3]==q).all(-1); B[y:y+a,x:x+l][k]=t[k]
    return m,T,B
# ------------------------------------------------------------------ formas
def arco(v,pose='parado'):
    at=pose=='ataque'; base=_a2('2',pose); ps=[p for p in base['p'] if not p['n'].startswith(('arco_','punho_','dedo_','corda','flecha')) and p['n'] not in('umero','cotovelo')]
    # as mesmas contas da A
    if at: omb,cot,F_,S_=v3(9,-17,-2),v3(9,-17,-21),v3(0,0,-1),v3(.04,-1,0)
    else: omb,cot,F_,S_=v3(9,-16,0),v3(22,-6,-6),uni(v3(.88,0,-.48)),uni(v3(.06,-1,.02))
    F_=uni(F_-S_*(F_@S_)); N_=uni(np.cross(S_,F_)); N_=N_ if N_@v3(0,0,-1)>=0 and not at else -N_ if not at else (N_ if N_[0]>0 else -N_); puxa=13 if at else 0
    pt=[(0,0),(9,-.5),(18,-5),(24,-11)] if not at else [(0,0),(8.5,-2.5),(15.5,-9.5),(19,-17)]
    g=lambda s,f,n=0:cot+S_*s+F_*f+N_*n
    comp=np.cumsum([0]+[np.hypot(q[0]-p[0],q[1]-p[1]) for p,q in zip(pt,pt[1:])]); TOT=comp[-1]
    def curva(l,t,fora=0,lado=0):
        """ponto do arco: l=1 em cima, -1 embaixo; t de 0 (cotovelo) a 1 (ponta); fora: para longe do corpo"""
        t=t*(.93 if l<0 else 1)
        i=min(2,int(np.searchsorted(comp,t*TOT,'right'))-1); k=(t*TOT-comp[i])/(comp[i+1]-comp[i]); p,q=np.array(pt[i]),np.array(pt[i+1]); d=uni(q-p); x,y=p+(q-p)*k; nx,ny=-d[1],d[0]
        if ny<0: nx,ny=-nx,-ny
        return g(l*(x+nx*fora),y+ny*fora,lado),uni(S_*l*d[0]+F_*d[1]),uni(S_*l*nx+F_*ny)
    seg=lambda n,a,b,w,m,p=None,passa=1,fr=None:ps.append(P(n,tuple(a),euler(eixo(b-a,fr if fr is not None else F_)),[C(-w/2,0,-(p or w)/2,w,max(1,round(np.linalg.norm(b-a)+passa)),p or w,m)]))
    # úmero: osso até a metade, depois o material vai tomando conta
    fr=(0,-1,0) if at else (0,0,-1); um=osso('umero',omb,cot-uni(cot-omb),5,mat='e2haste',no=(0,0),frente=fr); L=um['c'][0]['t'][1]; m=L//2-1
    um['c']=[C(-3,-1.5,-3,6,3,6,'e2junta'),C(-2.5,1,-2.5,5,m-1,5,'e2haste'),C(-2.5,m,-2.5,5,L-m,5,'em'+v)]; ps.append(um); Um=lambda y,w,h,m_,x,z,p=None:um['c'].append(C(x,L-y,z,w,h,p or w,m_))
    # os dois ossos do antebraço partido: brancos, abertos em V, sumindo dentro do material
    def rachado(c1=9,c2=8,n=2.6,w=3):
        for l,k in((1,c1),(-1,c2)):
            for q in(1,-1): seg(f'radio{l}{q}',g(-l*.6,-1.4+.5*l,q*(n+.1)),curva(l,(k+1)/TOT,-.6,q*(n+.35))[0],w,'la'+v,2,passa=0)
    ponta={}
    if v=='D':
        rachado(9,8,2.9)
        ps.append(P('no',tuple(cot),euler(eixo(-S_,F_)),[C(-3.5,-4,-3,7,8,7,'madt'),C(-2.5,-2,-5,4,5,2,'mad')]))
        z=[(0,0,0),(.24,1.2,.9),(.46,-1,-1),(.70,1,.8),(1,0,0)]
        for l in(1,-1):
            for i,w in enumerate((6,5,5,4)): (t0,f0,n0),(t1,f1,n1)=z[i],z[i+1]; seg(f'tronco{l}{i}',curva(l,t0,f0,n0*l)[0],curva(l,t1,f1,n1*l)[0],w,'mad' if i else 'madt')
            h=[curva(l,.08+.86*i/7,3.1*np.cos(i*np.pi/2+(l<0)*1.6),3.1*np.sin(i*np.pi/2+(l<0)*1.6))[0] for i in range(8)]          # raiz enrolada em volta
            for i in range(7): seg(f'raiz{l}{i}',h[i],h[i+1],2,'madc')
            p,d,f=curva(l,1); seg(f'galho{l}a',p,p+d*7+f*1.5,3,'mad'); seg(f'galho{l}b',p-d,p+f*5+d*3.5+N_*1,2,'madc'); seg(f'galho{l}c',p+d*3,p+d*7-f*3-N_*1.5,1,'madc')
            for k,(t,q,c) in enumerate(((.36,1,6),(.74,-1,5))):   # raízes finas penduradas, sempre para baixo
                b=curva(l,t,1.5,q*2)[0]; seg(f'fina{l}{k}',b,b+v3(.8*q,c if l>0 else c-1,0),1,'madt')
            ponta[l]=p-f*1.5
        for y,w,h_,x,zz in((L-3,2,L-4,-3.2,-3.2),(L-6,2,L-7,1.4,-3.3),(L-5,2,L-6,1.5,1.5)): Um(y,w,h_,'madc',x,zz)
    if v=='E':
        rachado(9,8,3.1)
        ps.append(P('no',tuple(cot),euler(eixo(-S_,F_)),[C(-3.5,-3.5,-3.5,7,7,7,'amee')]))
        q45=uni(F_+N_)
        for l in(1,-1):
            c=[curva(l,t)[0] for t in(0,.36,.72,1)]           # três prismas retos: quinas duras em vez de curva
            for i,(w,mm) in enumerate(((6,'amee'),(5,'ame'),(4,'amec'))): seg(f'prisma{l}{i}',c[i],c[i+1],w,mm); seg(f'prismb{l}{i}',c[i]+(c[i+1]-c[i])*.04,c[i+1],w-1,mm,fr=q45)
            p,d,f=curva(l,1); seg(f'bico{l}a',p,p+d*5+f*1,3,'amec'); seg(f'bico{l}b',p+d*4+f*.8,p+d*(9 if l>0 else 6.5)+f*2,2,'amec',passa=0)
            for k,(t,c_,w,ab,n) in enumerate(((.20,6,3,.7,1.2),(.42,8,3,.9,-1),(.66,6,2,1.1,1),(.86,5,2,1.0,-.6))):   # lascas crescidas para fora
                b,d,f=curva(l,t,1,n); e=uni(f+d*ab+N_*n*.25); seg(f'lasca{l}{k}a',b,b+e*(c_*.65),w,'ame' if k%2 else 'amec'); seg(f'lasca{l}{k}b',b+e*(c_*.6),b+e*(c_+1),w-1,'amec',passa=0)
            ponta[l]=p-uni(f)*1
        for y,w,h_,x,zz in((L-4,2,5,-3.4,-3.3),(L-8,3,5,.7,-3.6),(L-6,2,4,1.6,1.4)): Um(y,w,h_,'amec' if w==2 else 'ame',x,zz)
    if v=='F':
        rachado(8,7,3.4)
        ps.append(P('no',tuple(cot),euler(eixo(-S_,F_)),[C(-4,-3,-3.5,8,6,7,'cob0'),C(-3,-1.5,-4.8,6,3,2,'cob1')]))
        for l in(1,-1):
            for i in range(5):                               # placas que se sobrepõem, como escamas, abrindo para fora
                t0,t1=i*.2,min(1,i*.2+.24); w=(8,8,7,6,5)[i]; a0,b0=curva(l,t0,0)[0],curva(l,t1,1.7)[0]; seg(f'placa{l}{i}',a0,b0,w,f'cob{min(3,1+i//2+(i>0))}' if i<4 else 'cob3',(5,5,4,4,3)[i])
            for i in range(3): seg(f'miolo{l}{i}',g(l*pt[i][0],pt[i][1]-1.2),g(l*pt[i+1][0],pt[i+1][1]-1.2),(5,4,3)[i],'cob0',3)
            p,d,f=curva(l,1); seg(f'bico{l}',p,p+d*5+f*3,4,'cob3',3); seg(f'bico{l}b',p+d*4+f*2.5,p+d*6+f*6,2,'cob2',2)
            ponta[l]=p-f*2.5
        for y,w,h_,x,zz in((L-3,3,4,-3.3,-3.3),(L-7,3,5,.4,-3.4),(L-6,3,4,.5,.5)): Um(y,w,h_,'cob1' if y>L-5 else 'cob2',x,zz)
    if v=='G':
        rachado(9,8,3.5)
        ps.append(P('no',tuple(cot),euler(eixo(-S_,F_)),[C(-4,-3,-3.5,8,6,8,'ard')]))
        for l in(1,-1):
            for i in range(3): seg(f'veio{l}{i}',g(l*pt[i][0],pt[i][1]),g(l*pt[i+1][0],pt[i+1][1]),3,'red')            # miolo aceso, visto pelos vãos
            ts=(.13,.33,.53,.72,.90)
            for i,t in enumerate(ts):                        # pedras empilhadas, tortas, com vão entre elas
                c,d,f=curva(l,t,(.6,-.5,.7,-.3,.2)[i],(.4,-.6,.5,-.4,.3)[i]); w=(7,7,6,5,4)[i]; h_=(5,5,5,4,4)[i]; R=eixo(uni(d+N_*(.12,-.16,.14,-.12,.1)[i]*l+f*(.1,-.12,.1,.12,-.1)[i]),F_)@gerar.rot((0,(8,-14,16,-10,12)[i],0)); ps.append(P(f'pedra{l}{i}',tuple(c),euler(R),[C(-w/2,-h_/2,-w/2,w,h_,w,'ard')]))
            p,d,f=curva(l,1); seg(f'bico{l}a',p-d*.3,p+d*3.5+f*.8,3,'ardl'); seg(f'bico{l}b',p+d*4+f*.9,p+d*7+f*2,2,'ardl',passa=0); ponta[l]=p-f*1.5
        for y,w,h_,x,zz in((L-3,3,4,-3.2,-3.4),(L-8,3,4,.5,-3.3),(L-6,3,3,.5,.6)): Um(y,w,h_,'ardl',x,zz)
    if v=='H':
        rachado(9,8,3.0)
        ps.append(P('no',tuple(cot),euler(eixo(-S_,F_)),[C(-3.5,-4,-3.5,7,8,7,'scu')]))
        for l in(1,-1):
            for i,w in enumerate((6,5,4)): seg(f'massa{l}{i}',g(l*pt[i][0],pt[i][1]),g(l*pt[i+1][0],pt[i+1][1]),w,'scu')
            for k,(t,w,f_,n) in enumerate(((.22,6,1.6,-1.2),(.45,6,.6,1.4),(.66,5,1.4,-1),(.88,5,.4,.8))):          # caroços: o sculk cresce em bolhas
                c,d,f=curva(l,t,f_,n); ps.append(P(f'caroco{l}{k}',tuple(c),euler(eixo(d,F_)@gerar.rot((0,(20,-15,25,-20)[k],0))),[C(-w/2,-w/2,-w/2,w,w-1,w,'scun')]))
            p,d,f=curva(l,1); seg(f'antena{l}a',p,p+d*4+f*3,3,'scun'); seg(f'antena{l}b',p+d*3.4+f*2.6,p+d*(9 if l>0 else 7)+f*(3.6 if l>0 else 5),2,'scup',passa=0); seg(f'antena{l}c',p,p+d*6-f*2.5,2,'scup',passa=0)
            for k,(t,c_,n) in enumerate(((.33,5,1),(.57,5,-1))): b,d,f=curva(l,t,2,n); seg(f'fio{l}{k}',b,b+f*c_+d*2,1,'scup',passa=0)
            ponta[l]=p-f*1.5
        for y,w,h_,x,zz in((L-2,3,L-4,-3.3,-3.3),(L-6,3,5,.6,-3.4),(L-5,3,5,.6,.5)): Um(y,w,h_,'scun',x,zz)
    # corda e flecha
    F='fio'+v; no_=g(0,pt[3][1]-2-puxa); esp=1
    def fi(n,p,q): ps.append(P(n,tuple(p),euler(eixo(q-p)),[C(-.5,0,-.5,1,round(np.linalg.norm(q-p)),1,F)]))
    if at: fi('corda1',ponta[1],no_); fi('corda2',ponta[-1],no_)
    else: fi('corda1',ponta[1],ponta[-1])
    if v=='D':                                         # teia: fiapos cruzados perto das pontas
        for l in(1,-1):
            for k,(t,r) in enumerate(((.80,.12),(.62,.22))): fi(f'teia{l}{k}',curva(l,t,-1)[0],ponta[l]+((no_ if at else ponta[-l])-ponta[l])*r*(1 if at else .8))
    if at:
        a_,b_=no_,g(0,11); L=round(np.linalg.norm(b_-a_)); h=dict(D=('madc','e2dedo'),E=('ame','amec'),F=('cobf','cob3'),G=('ardl','red'),H=('scun','fioH'))[v]
        ps.append(P('flecha',tuple(a_),euler(eixo(b_-a_,(0,-1,0))),[C(-1,0,-1,2,L-6,2,h[0]),C(-2,L-7,-1.5,4,4,3,h[1]),C(-1,L-3,-1,2,3,2,h[1]),C(-.5,L,-.5,1,2,1,h[1])]))
    return dict(tam=(128,128),p=ps)
