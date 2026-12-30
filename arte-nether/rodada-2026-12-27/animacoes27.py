"""Animações dos mutantes do Nether (27/12/2026): andar, flutuar e atacar. Uso: python animacoes27.py [bicho ...] [mede] [gif] [prancha]"""
import sys; ARG=sys.argv[1:]; sys.argv=sys.argv[:1]
import exporta27 as E
from exporta27 import *
pi2=2*np.pi; S=lambda u:np.sin(pi2*u); C=lambda u:np.cos(pi2*u); sm=lambda u:u*u*(3-2*u)
BASE={n:E.MODELOS[n]['f'][0] for n in E.MODELOS if n!='ghast'}
# ---------------------------------------------------------------- motor
def copia(ps): return [dict(p,f=copia(p['f'])) for p in ps]
def mexe(ps,ed):
    """ed: {caminho ou nome: (rx,ry,rz[,dx,dy,dz[,escala]])}, somados ao modelo; escala pode ter três valores; 'L:nome' gira no eixo da própria peça"""
    q=copia(ps); todos={c:p for c,_,p in percorre(q)}; curto={}
    for c in todos: curto.setdefault(c.split('/')[-1],c)
    for k,v in ed.items():
        loc=k.startswith('L:'); k=k[2:] if loc else k; p=todos[k if k in todos else curto[k]]
        if loc: p['r']=(p['r'] if isinstance(p['r'],np.ndarray) else rot(p['r']))@rot(v[:3])
        elif any(v[:3]): p['r']=tuple(np.array(euler(p['r']))+np.array(v[:3],float))
        if len(v)>3: p['p']=tuple(np.array(p['p'],float)+np.array(v[3:6],float))
        if len(v)>6: p['s']=p.get('s',1)*(np.array(v[6],float) if np.ndim(v[6]) else v[6])
    return q
def gira(ps,r,centro,d=(0,0,0),so=None):      # o bicho inteiro (ou as raízes de 'so') gira em torno de um ponto
    R=rot(r); o=np.array(centro,float); v={}
    for p in ps:
        n=p['n']; v[n]=v.get(n,0)+1; n=n+('_%d'%v[n] if v[n]>1 else '')
        if so is None or n in so: p['p']=tuple(R@(np.array(p['p'],float)-o)+o+np.array(d,float)); p['r']=R@(p['r'] if isinstance(p['r'],np.ndarray) else rot(p['r']))
    return ps
def caixas2(ps,Rm=np.eye(3),o=np.zeros(3),cam=''):
    v={}
    for p in ps:
        n=p['n']; v[n]=v.get(n,0)+1; n=cam+'/'+n+('_%d'%v[n] if v[n]>1 else ''); o2=o+Rm@np.array(p['p'],float); R2=Rm@(p['r'] if isinstance(p['r'],np.ndarray) else rot(p['r']))*p.get('s',1)
        for k in p['c']: yield n,o2,R2,np.array(k['p'],float),np.array(k['t'],float)
        yield from caixas2(p['f'],R2,o2,n)
CANTOS=np.array([(a,b,c) for a in(0,1) for b in(0,1) for c in(0,1)],float)
def baixo(ps,pref):      # ponto mais baixo das peças que começam por pref
    m=-1e9
    for n,o,R,p,t in caixas2(ps):
        if any((n+'/').startswith('/'+q+'/') for q in pref) and min(t)>.05: m=max(m,(o[1]+((p+CANTOS*t)@R.T)[:,1]).max())
    return m
def pisa(ps,pernas,alvo):      # sobe ou desce o bicho todo até o pé mais baixo encostar no chão
    d=alvo-max(baixo(ps,[q]) for q in pernas)
    for p in ps: p['p']=(p['p'][0],p['p'][1]+d,p['p'][2])
    return ps
def nao_fura(ps,pecas,alvo=24.):      # cada pata (ou corrente) que furaria o chão sobe o necessário, sozinha
    for p in ps:
        if p['n'] in pecas:
            d=baixo([dict(p,n='x')],['x'])-alvo
            if d>0: p['p']=(p['p'][0],p['p'][1]-d,p['p'][2])
    return ps
def cruza2(ps,fa,fb,passo=.5):
    cs=list(caixas2(ps)); A=[c for c in cs if fa(c[0]) and min(c[4])>.05]; B_=[c for c in cs if fb(c[0]) and min(c[4])>.05]; pts=[]
    if not A or not B_: return 0.
    for n,o,R,p,t in A: g=[np.arange(passo/2,q,passo) if q>passo else np.array([q/2]) for q in t]; pts.append(o+(np.stack(np.meshgrid(*g,indexing='ij'),-1).reshape(-1,3)+p)@R.T)
    q=np.concatenate(pts); m=np.zeros(len(q),bool)
    for n,o,R,p,t in B_:
        if abs(np.linalg.det(R))<1e-9: continue
        l=(q-o)@np.linalg.inv(R).T; m|=((l>p+.05)&(l<p+t-.05)).all(1)
    return len(np.unique(np.floor(q[m]/passo),axis=0))*passo**3
def passo(u,A,ap=.6,sobe=2.):      # um pé: apoiado vai para trás em linha reta; no ar volta para a frente. Devolve (ângulo, subida)
    u=u%1
    if u<ap: return -A+2*A*u/ap,0.
    v=(u-ap)/(1-ap); return A-2*A*sm(v),-sobe*np.sin(np.pi*v)
def mist(a,b,u):      # entre duas poses (dicionários)
    r={}
    for k in {**a,**b}:
        x=a.get(k); y=b.get(k); n=max(len(x or ()),len(y or ())); pad=lambda v:[np.array(q,float) for q in (list(v or ())+[0,0,0,0,0,0,1][len(v or ()):])[:n]]; r[k]=tuple(p*(1-u)+q*u for p,q in zip(pad(x),pad(y)))
    return r
EASE=dict(sm=sm,lin=lambda u:u,bate=lambda u:u**2.6,solta=lambda u:1-(1-u)**2.4)
def chaves(seq):      # [(nome, quadros até chegar, pose, tipo)]: começa na primeira pose e chega em cada uma
    ps=[seq[0][2]]; nomes=[[seq[0][0],0]]
    for i in range(1,len(seq)):
        n,k,p,*t=seq[i]; nomes.append([n,len(ps)]); ps+=[mist(seq[i-1][2],p,EASE[t[0] if t else 'sm']((j+1)/k)) for j in range(k)]
    return ps,nomes
def an(poses,ms=60,repete=True,nomes=(),marcas=None,vel=0,desl=None,obs=None,pes=None): return dict(ms=ms,poses=poses,nomes=list(nomes),repete=repete,marcas=marcas or {},vel=vel,desl=desl,obs=obs)
def comp(n,p): return next(q for c,_,q in percorre(BASE[n]) if c==p)
def veloc(L,A,k,ap,e=1.): return 2*L*np.sin(np.radians(A))/(k*ap)*e      # pixels por quadro para o pé não escorregar
# ---------------------------------------------------------------- Piglins: andar
def anda_barbaro(n,k=22,A=21):
    o=[]
    for i in range(k):
        u=i/k; a,la=passo(u,A); b,lb=passo(u+.5,A); g=S(u+.05); ed=dict(pd=(a,0,0,0,la,0),pe=(b,0,0,0,lb,0))
        tr=dict(c=(1.6*C(2*u),-7*g,2.6*S(u-.1),0,0,0),cabeca=(-1.6*C(2*u-.12),6*g,-2.6*S(u-.1)))
        if n=='barbaro_martelao':
            bal=np.array([2.2*g,.9*C(2*u-.15)-5,1.*g-5]); r=T.REP; q=T.barbaro_b(**{**r,'corpo':(21+1.6*C(2*u),-4*g,2.*S(u-.1)),'olha':(-1,-1*g,0),'md':tuple(np.array(r['md'])+bal),'me':tuple(np.array(r['me'])+bal*np.array([1,1.3,.5]))}); q=mexe(q,ed)
        else: q=mexe(BASE[n],{**ed,**tr,'c/b-1':(9*g,0,2*C(2*u)),'c/b1':(-9*g,0,-2*C(2*u)),'om-1':(4*g,0,0),'om1':(-4*g,0,0)})
        o.append(pisa(q,('pd','pe'),24.6))
    return an(o,vel=veloc(18.6,A,k,.6),marcas=dict(pisada=[0,k//2]),obs='passo pesado: a cada pisada o tronco cai um pouco; bom lugar para um som grave e poeira')
def anda_piglin(n,k=16,A=27):
    o=[]
    for i in range(k):
        u=i/k; a,la=passo(u,A,.58,1.5); b,lb=passo(u+.5,A,.58,1.5); g=S(u+.05)
        o.append(pisa(mexe(BASE[n],{'raiz/pd':(a-8,0,0,0,la,0),'raiz/pe':(b+8,0,0,0,lb,0),'raiz/c':(1*C(2*u),5*g,1.5*S(u-.1)),'t':(1.5*C(2*u-.1),-11*g,-1*S(u-.1)),'cabeca':(-2.*C(2*u-.15),6*g,0),'b1':(9*g,0,1.5*C(2*u)),'b2':(-26*g-6,0,-2*C(2*u))}),('raiz',) if 0 else ('raiz/pd','raiz/pe'),24.1))
    return an(o,vel=veloc(11,A,k,.58,1.35),marcas=dict(pisada=[0,k//2]))
def anda_zumbi(k=28):
    o=[]
    for i in range(k):      # perna direita dá o passo; a esquerda é arrastada, porque o bração pesa daquele lado
        u=i/k; a,la=passo(u,19,.62,1.6); b,lb=passo(u+.46,12,.5,.3); g=S(u); h=S(u-.12)
        o.append(pisa(mexe(BASE['piglin_zumbi'],{'pd':(a-14,0,0,0,la,0),'pe':(b+12,0,0,0,lb,0),'c':(2.5*C(2*u),6*g,-4.5*S(u+.08)),'cabeca':(-2*C(2*u-.2),-4*h,5*S(u-.05)),'b1':(7*g-3,0,2*C(u)+3),'b2':(6*S(u-.2)-5,0,2.5*C(u-.2)-5)}),('pd','pe'),24.6))
    return an(o,vel=veloc(15,15,k,.55),marcas=dict(pisada=[0],arrasta=[k//2-2,k-6]),obs='manca: um passo firme e um arrastado; o bração balança atrasado')
# ---------------------------------------------------------------- Hoglin e Zoglin
Q4=('fd','fe','td','te')
def quatro(b,k,A,ap,ph,sobe,f):
    o=[]
    for i in range(k):
        u=i/k; ed=f(u)
        for n,q in zip(Q4,ph): a,l=passo(u+q,A,ap,sobe); ed[n]=(a,0,0,0,l,0)
        o.append((u,mexe(BASE[b],ed)))
    return o
CR={'hoglin':[c for c,_,p in percorre(BASE['hoglin']) if c.startswith('c/zfo') and c.count('/')==1],'zoglin':[c for c,_,p in percorre(BASE['zoglin']) if c.startswith('c/zaf') and c.count('/')==1]}
COST=[f'c/k{i}{l}' for i in range(4) for l in(-1,1)]
def corpo4(b): return [q for q in(('c','cabeca','co1','co2') if b=='zoglin' else ('c','cabeca'))]
def anda4(b,k=26,A=17):
    z=b=='zoglin'
    def f(u):
        ed=dict(c=(1*S(2*u),0,2.2*S(u),0,.6*C(2*u),0),cabeca=(3.5*S(2*u-.12),3*S(u-.1),-1.5*S(u),0,.6*C(2*u),0))
        for j,n in enumerate(CR[b]): ed[n]=(5*S(2*u-.1*j)-4,0,3*S(u-.08*j))
        if z: ed.update(co1=(7*S(u),0,3*C(u)),co2=(-7*S(u-.1),0,-3*C(u))); ed.update({c:(0,0,(1.5 if c[-1]=='1' and c[-2]!='-' else -1.5)*S(2*u-.1*int(c[3]))) for c in COST})
        return ed
    o=[pisa(q,Q4,24.) for u,q in quatro(b,k,A,.68,(.25,.75,0,.5),1.8,f)]; return an(o,vel=veloc(17,A,k,.68),marcas=dict(pisada=[round(k*q)%k for q in(0,.25,.5,.75)]))
def galope(b='hoglin',k=9,A=29):
    def f(u): return {'cabeca':(-9+3*S(u),0,0,0,1,-1.2),**{n:(-16+5*S(u-.1*j),0,3*S(2*u)) for j,n in enumerate(CR[b])}}
    o=[]
    for u,q in quatro(b,k,A,.45,(0,.08,.5,.58),3.5,f):
        [p.update(p=(p['p'][0],p['p'][1],p['p'][2]+2.6)) for p in q if p['n'] in('fd','fe')]; gira(q,(4.5*S(u+.2),0,0),(0,8,2),(0,-1.5*abs(S(u+.1)),0)); o.append(pisa(q,Q4,24.-1.2*max(0,S(2*u+.1))))
    return an(o,vel=veloc(17,A,k,.45),marcas=dict(pisada=[0,k//2]),obs='repetir enquanto durar a corrida')
def seq4(b,seq,pre=lambda q,e:q,**k):
    ps,nm=chaves(seq); o=[]
    for e in ps:
        e=dict(e); g=e.pop('G',(0,)*6); so=corpo4(b)+(['fd','fe'] if e.pop('F',(0,))[0]>.5 else []); cb=e.get('cabeca',(0,)*6); rec=2.6*np.clip(abs(cb[5]) if len(cb)>5 else 0,0,1.2)/1.2; e.update({n:tuple(np.array(list(e.get(n,()))+[0]*(6-len(e.get(n,()))),float)+np.array([0,0,0,0,0,rec])) for n in('fd','fe')}); q=gira(mexe(BASE[b],e),g[:3],(0,6,15),g[3:6],None if g and k.get('tudo') else so); o.append(nao_fura(q,Q4+('co1','co2'),24.2))
    return o,nm
def hoglin_aviso():
    P0={}; ab=dict(G=(2,0,0,0,1.,2.5),cabeca=(3,0,0,0,2.5,-1.2)); r1={**ab,'fd':(-13,0,0,0,-4,0)}; r2={**ab,'fd':(24,0,0,0,-.6,0),'cabeca':(6,-6,3,0,2.5,-1.2)}
    o,n=seq4('hoglin',[('Parado',0,P0),('Abaixa a cabeça: aviso',8,ab),('Raspa 1',4,r1),('puxa',5,r2,'bate'),('Raspa 2',4,r1),('puxa',5,r2,'bate'),('Raspa 3',4,r1),('puxa',5,r2,'bate'),('Encolhe',5,{**ab,'G':(4,0,0,0,1.8,5),'cabeca':(-1,0,0,0,1.2,-1.2)})]); return an(o,repete=False,nomes=[n[1],n[2],n[4],n[6],n[8]],marcas=dict(raspada=[n[3][1]+3,n[5][1]+3,n[7][1]+3],dispara=len(o)-1),obs='dá 2,4 segundos para sair da frente; poeira no casco direito em cada raspada')
def hoglin_joga():
    R=(0,0,0); o,n=seq4('hoglin',[('Correndo',0,dict(cabeca=(-9,0,0,0,1,-1.2),G=(3,0,0,0,1,-2))),('Arremessa para o alto',3,dict(cabeca=(-60,0,0,0,0,.6),G=(-13,0,0,0,-1,-3),fd=(-22,0,0,0,-7,0),fe=(-30,0,0,0,-7,0)),'solta'),('Segura',4,dict(cabeca=(-66,0,0,0,0,.6),G=(-15,0,0,0,-1,-2),fd=(-28,0,0,0,-8,0),fe=(-36,0,0,0,-8,0))),('Cai nas patas',5,dict(cabeca=(0,0,0,0,1,-1.2),G=(3,0,0,0,1.2,0)),'bate'),('Volta',7,{})]); return an(o,repete=False,nomes=n,marcas=dict(acerta=1,jogador_solto=3,pisada=12),obs='o jogador sai para cima e para a frente no quadro 3')
def hoglin_bate():
    o,n=seq4('hoglin',[('Correndo',0,dict(cabeca=(-9,0,0,0,1,-1.2))),('Bate na parede',2,dict(cabeca=(-16,0,5,0,0,-1.2),G=(5,0,0,0,1.5,1),td=(10,0,0),te=(10,0,0)),'bate'),('Ricocheteia',5,dict(cabeca=(-34,8,-10,0,0,-1.2),G=(-6,0,0,0,0,5),fd=(-14,0,6,0,-2,0),fe=(-10,0,-6,0,-1,0)),'solta'),('Cambaleia',8,TONTO(0))]); return an(o,repete=False,nomes=n,marcas=dict(batida=2),obs='termina no primeiro quadro de tonto')
def TONTO(u): return dict(cabeca=(-10+7*C(3*u),14*S(3*u),9*C(3*u),0,-1,-1.2),G=(1.2*C(3*u),0,3.5*S(3*u-.12),0,1.,0),fd=(-6,0,9),fe=(7,0,-9),td=(6,0,7),te=(-5,0,-7),**{n:(5*C(3*u-.1*j),0,7*S(3*u-.1*j)) for j,n in enumerate(CR['hoglin'])})
def hoglin_tonto(k=50):
    o=[]
    for i in range(k): e=TONTO(i/k); g=e.pop('G'); e.update({n:e[n]+(0,0,2.6) for n in('fd','fe')}); o.append(nao_fura(gira(mexe(BASE['hoglin'],e),g[:3],(0,14,2),g[3:],corpo4('hoglin')),Q4,24.2))
    return an(o,marcas=dict(voltas_da_cabeca=3),obs='3 segundos exatos; estrelas ou fumaça girando acima da cabeça ficam por conta de partículas')
def zoglin_ataque():
    ri=lambda a:{c:(0,0,a*(1 if not c.endswith('-1') else -1)) for c in COST}; ch=lambda a:dict(co1=(a,0,0),co2=(a*.8,0,0))
    o,n=seq4('zoglin',[('Parado',0,{}),('Abre as costelas: aviso',9,dict(cabeca=(-34,26,10,0,0,-1.2),G=(-5,0,0,0,0,3),fd=(-8,0,0,0,-1,0),**ri(-14),**ch(10))),('Segura',3,dict(cabeca=(-38,29,12,0,0,-1.2),G=(-6,0,0,0,0,3.5),fd=(-10,0,0,0,-1.4,0),**ri(-18),**ch(13))),('Rasga para a esquerda dele',3,dict(cabeca=(-4,-27,-8,0,0,-1.2),G=(4,0,0,0,1,-5),**ri(-4),**ch(-16)),'bate'),('Puxa',4,dict(cabeca=(-22,-29,-12,0,0,-1.2),G=(-2,0,0,0,0,0),**ri(-6),**ch(6))),('Rasga de volta',3,dict(cabeca=(-3,26,10,0,0,-1.2),G=(4,0,0,0,1,-5),**ri(-4),**ch(-14)),'bate'),('Volta',8,{})]); return an(o,repete=False,nomes=n,marcas=dict(acerta=[n[3][1]+2,n[5][1]+2]),obs='dois golpes de presa; o aviso dura 0,7 s')
CAIDO=dict(cabeca=(-33,8,14,0,0,-1.2),G=(0,0,2,0,13.2,0),fd=(-86,34,0,-2,15.,0),fe=(-84,-38,0,2,15.,0),td=(84,-16,0,0,10.6,0),te=(80,18,0,0,10.6,0),**{c:(0,0,-14 if not c.endswith('-1') else 14) for c in COST},co1=(68,0,-4,0,0,0),co2=(74,0,6,0,0,0),**{c:(0,0,0,0,0,0,.12) for c in CR['zoglin']},zo=(0,0,0,0,0,0,.12))
def zoglin_cair():
    fg=lambda s:{**{c:(0,0,0,0,0,0,s) for c in CR['zoglin']},'zo':(0,0,0,0,0,0,s)}
    o,n=seq4('zoglin',[('De pé',0,{}),('Leva o golpe',3,dict(cabeca=(-30,-14,-10),G=(-4,0,0,0,0,3),**fg(1.15)),'solta'),('Cambaleia',7,dict(cabeca=(-10,12,10,0,0,-1.2),G=(3,0,5,0,1,0),fd=(-14,0,6),te=(10,0,-6),**fg(.7))),('Joelhos cedem',5,dict(cabeca=(-38,4,6,0,0,-1.2),G=(9,0,3,0,6.5,0),fd=(-52,30,0,-1,6,0),fe=(-48,-34,0,1,6,0),td=(16,0,0,0,1.5,0),te=(14,0,0,0,1.5,0),co1=(34,0,0),co2=(36,0,0),**fg(.4)),'bate'),('Cai',4,CAIDO,'bate'),('Quica',2,{**CAIDO,'cabeca':(-39,8,12,0,0,-1.2)},'solta'),('No chão, sem fogo',4,CAIDO)]); return an(o,repete=False,nomes=n,marcas=dict(cai_no_quadro=n[4][1]+3,fica_parado_no_quadro=len(o)-1),obs='o fogo encolhe até quase sumir (escala): parece morto. Segurar o último quadro cerca de 1 segundo')
def zoglin_levantar():
    fg=lambda s:{**{c:(0,0,0,0,0,0,s) for c in CR['zoglin']},'zo':(0,0,0,0,0,0,s)}; ri=lambda a:{c:(0,0,a*(1 if not c.endswith('-1') else -1)) for c in COST}
    tr=lambda j:{**CAIDO,**fg(.12+.25*j),'cabeca':(-33+3*(-1)**j,8-6*(-1)**j,14,0,0,-1.2),**ri(-14-5*(-1)**j)}
    o,n=seq4('zoglin',[('No chão',0,CAIDO)]+[('Treme e reacende' if j==0 else 'treme',2,tr(j)) for j in range(6)]+[('Empurra com as patas da frente',8,dict(cabeca=(-44,0,0,0,0,.4),G=(-14,0,0,0,7.,0),fd=(-24,10,4,0,1,0),fe=(-20,-10,-4,0,1,0),td=(66,-14,0,0,8.5,0),te=(62,14,0,0,8.5,0),co1=(20,0,0),co2=(24,0,0),**ri(-6),**fg(1.2))),('Fica de pé',7,dict(cabeca=(-6,0,0,0,0,-1.2),G=(4,0,0,0,1,0),**fg(1.1)),'sm'),('Ruge',4,dict(cabeca=(-52,0,0),G=(-5,0,0,0,0,2),**ri(-20),**fg(1.7)),'solta'),('ruge',8,dict(cabeca=(-56,5,0),G=(-5,0,0,0,0,2),**ri(-22),**fg(1.6))),('Volta',7,{})]); return an(o,repete=False,nomes=[n[0],n[1],n[7],n[8],n[9],n[11]],marcas=dict(reacende=1,volta_a_atacar=len(o)-1,rugido=n[9][1]),obs='na segunda vida o fogo pode ficar 20% maior')
# ---------------------------------------------------------------- Strider
ASS=[('na frente',(-3.,-14.4,-12.6)),('atrás',(-7.5,-14.4,11.))]      # quadril do jogador sentado, no espaço da parte c
def cavaleiro(i,u=0.):
    s='steve'; l=3*S(2*u-.1-.1*i); return P('cav%d'%i,(0,0,0),(0,0,0),[],[P('corpo',ASS[i][1],(-l*.4,0,0),[],[P('tr',(0,0,0),(l,0,0),[B(s,(16,16),-4,-12,-2,8,12,4)],[P('cb',(0,-12,0),(-l,8*(1-2*i),0),[B(s,(0,0),-4,-8,-4,8,8,8)]),P('bd',(-5,-10,0),(-42 if i==0 else -28,0,4),[B(s,(40,16),-3,-2,-2,4,12,4)]),P('be',(5,-10,0),(-42 if i==0 else -28,0,-4),[B(s,(32,48),-1,-2,-2,4,12,4)])]),P('pd',(-1.9,0,0),(-81,18,4),[B(s,(0,16),-2,0,-2,4,12,4)]),P('pe',(1.9,0,0),(-81,-18,-4),[B(s,(16,48),-2,0,-2,4,12,4)])])])
def anda_strider(k=28,A=15,sela=False):
    o=[]
    for i in range(k):
        u=i/k; ed={}
        for n,q in zip(('a','b','c_2','d'),(0,.5,.56,.06)): a,l=passo(u+q,A,.6,3.5); ed[n]=(a,0,0,0,l,0)
        ed['c']=(1.4*S(2*u-.1),0,2.4*S(u),0,1.*C(2*u),0)
        for j,(n,g) in enumerate((('fu1',3.2),('fu2',4),('fu3',5))): ed[n]=(g*S(2*u-.2-.05*j)*.6,0,-g*S(u-.12-.05*j))
        for j in range(3): ed['cd%d'%j]=(0,0,7*S(2*u-.15-.08*j)); ed['ce%d'%j]=(0,0,-7*S(2*u-.15-.08*j))
        for j in range(5): ed['pd%d'%j]=(9*S(u-.15-.07*j),0,0) if j>2 else (0,0,0)
        q=pisa(mexe(BASE['strider'],ed),('a','b','c_2','d'),25.); c=q[0]
        if sela: c['f']=c['f']+[cavaleiro(0,u),cavaleiro(1,u)]
        o.append(q)
    return an(o,vel=veloc(29,A,k,.6),marcas=dict(pisada=[0,k//2]),obs='os cogumelos e as cerdas balançam atrasados; na lava, tocar 1,6 vez mais rápido')
# ---------------------------------------------------------------- Blaze
def bl(u,pose,vr=1.,giro=None):
    g=360*u if giro is None else giro; e={'c':(2*S(u),0,1.5*C(u),0,-1.8*S(2*u),0),'elmo':(-1.5*S(u),0,0,0,-.5*S(2*u-.15),0),'sol':(0,0,g),'L:a2':(0,-g,0),'pud':(5*S(2*u-.1),0,0,0,2*S(2*u-.2),0),'pue':(5*S(2*u-.35),0,0,0,2*S(2*u-.45),0)}
    for k,v in pose.items(): x=list(e.get(k,(0,)*6))+[0]*(6-len(e.get(k,(0,)*6))); y=list(v)+[0]*(6-len(v)); e[k]=tuple(p+q for p,q in zip(x,y))
    return mexe(BASE['blaze'],e)
def blaze_flutua(k=48): return an([bl(i/k,{}) for i in range(k)],obs='a roda (sol) dá uma volta por ciclo e as varas giram ao contrário; a velocidade da roda pode crescer com a raiva. Apagar chama: esconder uma das partes c/sol/fs0 a fs7')
def blaze_soco():
    MD=dict(c=(0,-20,0),pud=(-30,0,0,14,-7,-32),pue=(0,0,0,3,-3,2),elmo=(6,14,0)); ME=dict(c=(0,20,0),pue=(-30,0,0,-14,-7,-32),pud=(0,0,0,-3,-3,2),elmo=(6,-14,0))
    seq_=[('Flutua',0,{}),('Arma a direita: aviso',9,dict(c=(-4,24,0),pud=(-20,0,0,-2,-10,2),pue=(-10,0,0,-3,-2,-6),elmo=(8,-16,0))),('Segura',3,dict(c=(-5,27,0),pud=(-24,0,0,-3,-11,2.5),pue=(-10,0,0,-3,-2,-6),elmo=(9,-18,0))),('Soco de direita',3,MD,'bate'),('Arma a esquerda',5,dict(c=(-3,-25,0),pue=(-22,0,0,3,-11,2.5),pud=(-10,0,0,3,-2,-6),elmo=(8,16,0))),('Soco de esquerda',3,ME,'bate'),('Volta',9,{})]
    ps,n=chaves(seq_); K_=len(ps); v=np.array([1+1.6*np.exp(-((i-13)/6)**2)+1.2*np.exp(-((i-22)/5)**2) for i in range(K_)]); g=np.r_[0,np.cumsum(v)[:-1]]; g=g/g[-1]*360
    return an([bl(i/(K_-1),p,giro=g[i]) for i,p in enumerate(ps)],repete=False,nomes=n,marcas=dict(acerta=[n[3][1]+2,n[5][1]+2]),obs='a roda acelera durante o aviso: é o sinal. Começa e termina na pose de flutuar')
CH=[f'fs{i}' for i in range(8)]
def blaze_anel():
    ab=lambda a,z=0:dict(pud=(-10,0,a,-3-a*.05,-6-a*.12,z),pue=(-10,0,-a,3+a*.05,-6-a*.12,z))
    sq_=[('Flutua',0,{}),('Roda acelera: aviso',12,dict(c=(-8,0,0),elmo=(10,0,0),sol=(0,0,0,0,0,0,.86),**ab(24))),('Segura',4,dict(c=(-11,0,0),elmo=(13,0,0),sol=(0,0,0,0,0,0,.82),**ab(30))),('Solta o anel',2,dict(c=(13,0,0),elmo=(-8,0,0),sol=(0,0,0,0,0,0,1.22),**ab(-6,-9)),'bate'),('Recua',5,dict(c=(6,0,0),sol=(0,0,0,0,0,0,.95),**ab(4,-3)),'solta'),('Volta',8,{})]
    ps,n=chaves(sq_); K_=len(ps); v=np.array([1+4.2*np.clip(i/16,0,1)**2 if i<17 else 1+4.2*np.exp(-(i-17)/4) for i in range(K_)]); g=np.r_[0,np.cumsum(v)[:-1]]; g=g/g[-1]*720; o=[]
    for i,p in enumerate(ps): p=dict(p); e=p.pop('sol',(0,)*6+(1.,)); q=bl(i/(K_-1),p,giro=g[i]); o.append(mexe(q,{'c/sol':(0,0,0,0,0,0,e[6] if len(e)>6 else 1.)}))
    return an(o,repete=False,nomes=n,marcas=dict(solta_o_anel=n[3][1]+1),obs='o anel é um projétil: nasce do tamanho da roda, no centro dela, e segue para a frente crescendo. A roda encolhe e acelera no aviso, e incha ao soltar')
def blaze_cai():
    ap=lambda a,b:{**{c:(0,0,0,0,0,0,a) for c in CH+['zcr','c/pud/zf','c/pue/zf']},'c/tr/zft':(0,0,0,0,0,0,b)}
    QD=dict(c=(80,0,0),elmo=(-42,14,0,0,1,-1),pud=(20,0,30,-4,0,3),pue=(20,0,-30,4,0,3))
    sq_=[('Última chama apaga',0,ap(1,1)),('Engasga',4,dict(c=(-10,0,6),elmo=(-14,0,0),pud=(0,0,0,-2,-5,0),pue=(0,0,0,2,-5,0),**ap(.05,.6)),'solta'),('Balança sem força',7,dict(c=(9,0,-9),elmo=(14,-10,0),pud=(20,0,0,0,2,0),pue=(20,0,0,0,3,0),**ap(.05,.35))),('Despenca',7,{**QD,**ap(.05,.05)},'bate'),('Quica',3,{**QD,'c':(73,0,3),'elmo':(-34,14,0,0,1,-1),**ap(.05,.05)},'solta'),('Caído e fraco',5,{**QD,**ap(.05,.05)})]
    ps,n=chaves(sq_); K_=len(ps); v=np.exp(-np.arange(K_)/6.); g=np.r_[0,np.cumsum(v)[:-1]]*9; qd=n[3][1]; fim=n[4][1]-1; o=[]
    for i,p in enumerate(ps):
        x=bl(0,p,giro=g[i]); w=np.clip((i-qd+1)/(fim-qd+1),0,1)**2.2; b=baixo([dict(x[0],f=[dict(f,f=[q for q in f['f'] if not q['n'].startswith('z')]) for f in x[0]['f']])],['c'])
        alvo=(b if w==0 else (1-w)*33+w*24)-(3. if n[4][1]<=i<n[4][1]+3 and i==n[4][1]+1 else 0); x[0]['p']=(x[0]['p'][0],x[0]['p'][1]+(alvo-b if w>0 else 0),x[0]['p'][2]); o.append(x)
    return an(o,repete=False,nomes=n,marcas=dict(cai_no_quadro=fim),obs='o último quadro fica encostado em y=24: tirar aos poucos, durante a queda, a altura a mais com que ele flutua. Esconder as chamas (fs0 a fs7, fogo do elmo, dos punhos e do tronco) no fim')
# ---------------------------------------------------------------- Cubo de Magma
def cubo(e): return pisa(mexe(BASE['cubo_de_magma'],e),('raiz/p-1','raiz/p1','raiz/c','raiz/b-1','raiz/b1'),24.)
sq=lambda y:(1/np.sqrt(y),y,1/np.sqrt(y))      # esmaga ou estica sem mudar o volume
BR=lambda r1,z1,r2=0,z2=0,r3=0,z3=0,d=(0,0,0),l2=0:{'b-1':(r1,0,z1,-d[0],d[1],d[2]),'b1':(r1,0,-z1,d[0],d[1],d[2]),'ab-1':(r2,0,z2),'ab1':(r2,0,-z2),'pu-1':(r3,0,z3),'pu1':(r3,0,-z3)}
def _bracos(alvo,semente=5):      # ângulos para o centro do punho direito chegar ao alvo (espaço da raiz) sem entrar no corpo; o esquerdo é o espelho
    g=np.random.default_rng(semente); P0=np.array([-14.,-23,-1]); base=np.array([-30,34,-10,-24,40,-10.]); best=np.zeros(6); bk=1e9; sg=60.; n=1
    corpo=rot((10,0,0)); gr=np.stack(np.meshgrid(np.linspace(-8,8,5),np.linspace(0,13,4),np.linspace(-8,8,5),indexing='ij'),-1).reshape(-1,3)
    for it in range(5000):
        q=best+g.normal(0,sg*max(.03,(1-it/5000)**2),6)*np.array([1,.7,.5,.5,.6,.4]); a=base+q; R=rot((a[0],0,a[1])); o=P0+R@[0,6,0]; R=R@rot((a[2],0,a[3])); o2=o+R@[0,8,0]; R=R@rot((a[4],0,a[5])); c=o2+R@[0,6.5,0]; pt=o2+gr@R.T; l=(pt-np.array([0,-6,3.]))@corpo
        den=((abs(l[:,0])<12.6)&(l[:,1]>-26.6)&(l[:,1]<-.6)&(abs(l[:,2])<10.6)).sum(); fora=np.clip(pt[:,1]-.2,0,None).sum(); meio=np.clip(pt[:,0]+.4,0,None).sum(); k=np.sum((c-np.array(alvo))**2)+30*den+20*fora+20*meio+.004*(q**2).sum()+.05*sum(max(0,abs(v)-75)**2 for v in(a[2],a[3],a[4],a[5]))
        if k<bk: bk,best=k,q
    r1,z1,r2,z2,r3,z3=best; print('punho em',alvo,'erro %.1f'%bk**.5,'ângulos',best.round(),file=sys.stderr); return BR(r1,z1,r2,z2,r3,z3)
_al={}
def PUNHO(*alvo): return _al.setdefault(alvo,None) or _al.__setitem__(alvo,_bracos(alvo)) or _al[alvo]
def cubo_seq(seq,**k): ps,n=chaves(seq); return [cubo(p) for p in ps],n
def cubo_pulo():
    o,n=cubo_seq([('Parado',0,{}),('Encolhe: aviso',9,dict(raiz=(0,0,0,0,0,0,sq(.8)),c=(6,0,0),**BR(24,8,-12,0))),('Segura',3,dict(raiz=(0,0,0,0,0,0,sq(.77)),c=(7,0,0),**BR(28,9,-14,0))),('Salta',3,dict(raiz=(0,0,0,0,0,0,sq(1.14)),c=(-8,0,0),**PUNHO(-26,-26,-16)),'solta'),('No alto, punhos erguidos',7,dict(raiz=(0,0,0,0,0,0,sq(1.04)),c=(-4,0,0),**PUNHO(-17,-44,-14),**{'p-1':(18,0,0),'p1':(18,0,0)})),('Desce',6,dict(raiz=(0,0,0,0,0,0,sq(1.1)),c=(4,0,0),**PUNHO(-19,-36,-22)),'bate'),('Esmaga',2,dict(raiz=(0,0,0,0,0,0,sq(.68)),c=(8,0,0),**PUNHO(-26,-9,-13)),'bate'),('Quica',5,dict(raiz=(0,0,0,0,0,0,sq(1.07)),c=(-2,0,0),**BR(-6,4))),('Volta',6,{})])
    a,b=n[3][1]+1,n[6][1]; h=np.zeros(len(o)); v=(np.arange(a,b)-a+1)/(b-a+1); h[a:b]=4.5*4*v*(1-v); f=np.zeros(len(o)); f[a:b]=5*v; f[b:]=5
    return an(o,repete=False,nomes=n,marcas=dict(sai_do_chao=a,bate_no_chao=b),desl=np.stack([f,h],1),obs='a altura e o avanço (deslocamento, em blocos) são do movimento da entidade, não do modelo; esmaga e estica usa escala de três valores (xScale, yScale, zScale)')
def cubo_soco():
    AL=PUNHO(-14,-48,-8); AM=PUNHO(-13,-50,-3); BA=PUNHO(-12,-8,-26)
    o,n=cubo_seq([('Parado',0,{}),('Ergue os punhos: aviso',10,dict(raiz=(0,0,0,0,0,0,sq(1.08)),c=(-10,0,0),**AL)),('Segura',4,dict(raiz=(0,0,0,0,0,0,sq(1.1)),c=(-13,0,0),**AM)),('Soca o chão',3,dict(raiz=(0,0,0,0,0,0,sq(.84)),c=(14,0,0),**BA),'bate'),('Onda',7,dict(raiz=(0,0,0,0,0,0,sq(.88)),c=(12,0,0),**BA)),('Volta',9,{})]); return an(o,repete=False,nomes=n,marcas=dict(onda_no_quadro=n[3][1]+2),obs='a onda no chão nasce no quadro da pancada e corre 1 bloco a cada 2 quadros')
def cubo_divide():
    tre=lambda j:dict(raiz=(0,0,0,.8*(-1)**j,0,0,sq(.9+.09*(-1)**j)*np.array(1+.02*j)),c=(3,0,2.5*(-1)**j),**BR(10,8,-10,0))
    o,n=cubo_seq([('Vida no fim',0,{}),('Desaba',7,dict(raiz=(0,0,0,0,0,0,sq(.82)),c=(8,0,0),**BR(18,4,-10,0)))]+[('Treme e incha' if j==0 else 'treme',2,tre(j)) for j in range(7)]+[('Achata e racha',4,dict(raiz=(0,0,0,0,0,0,(1.35,.42,1.35)),c=(0,0,0),**BR(20,30,0,0)),'bate')]); return an(o,repete=False,nomes=[n[0],n[1],n[2],n[9]],marcas=dict(troca_pelos_quatro_no_quadro=len(o)-1),obs='no último quadro o grande some e nascem os 4 menores (mesmo modelo, metade da escala) com a animação nascer')
def cubo_nasce():
    o,n=cubo_seq([('Bolinha',0,dict(raiz=(0,0,0,0,0,0,(.9,.62,.9)),**BR(30,-10,-40,0,-30,0))),('Voa',6,dict(raiz=(0,0,0,0,0,0,sq(1.12)),**PUNHO(-26,-30,-12)),'solta'),('Pousa',4,dict(raiz=(0,0,0,0,0,0,sq(.76)),**BR(12,12)),'bate'),('Fica de pé',6,{})]); k=len(o); v=np.minimum(np.arange(k)/10,1); return an(o,repete=False,nomes=n,marcas=dict(pousa=10),desl=np.stack([3*v,1.8*4*v*(1-v)],1),obs='um para cada diagonal; o deslocamento é da entidade')
# ---------------------------------------------------------------- Esqueleto Wither
def _c3():      # a terceira cabeça: a mesma do Wither, escondida dentro do peito até nascer
    b=copia(BASE['esqueleto_wither']); c=b[0]; h=next(p for p in c['f'] if p['n']=='c1'); c['f'].append(dict(copia([h])[0],n='c3',p=(0,6.,0),r=(-4,0,0),s=.05)); return b
BASE['esqueleto_wither']=_c3(); E.MODELOS['esqueleto_wither']['f']=[BASE['esqueleto_wither']]
def anda_esq(k=20,A=25):
    o=[]
    for i in range(k):
        u=i/k; a,la=passo(u,A,.58,1.2); b,lb=passo(u+.5,A,.58,1.2); g=S(u+.05); o.append(pisa(mexe(BASE['esqueleto_wither'],{'pa':(a,0,0,0,la,0),'pb':(b,0,0,0,lb,0),'c':(1.5*C(2*u),5*g,1.5*S(u)),'c1':(-2*C(2*u-.1),-4*S(u-.1),3*S(u)),'c2':(-2*C(2*u-.2),-4*S(u-.05),3*S(u-.15)),'bd':(7*g,0,0),'be':(-22*g+14,0,0),'rabo':(7*C(2*u-.2),0,9*S(u-.1))}),('pa','pb'),24.))
    return an(o,vel=veloc(11.6,A,k,.58),marcas=dict(pisada=[0,k//2]),obs='as duas cabeças balançam fora de ritmo uma da outra')
def esq_seq(seq): ps,n=chaves(seq); return [pisa(mexe(BASE['esqueleto_wither'],p),('pa','pb'),24.) for p in ps],n
def esq_cajado():
    o,n=esq_seq([('Parado',0,{}),('Ergue o cajado: aviso',9,dict(c=(-10,14,0),bz=(0,0,-14),bd=(-82,0,0),caj=(0,0,0),be=(-30,0,-14),c1=(-6,-10,0),c2=(-6,-10,0),pa=(10,0,0),pb=(-10,0,0))),('Segura',3,dict(c=(-13,17,0),bz=(0,0,-14),bd=(-92,0,0),be=(-34,0,-16),c1=(-6,-12,0),c2=(-6,-12,0),pa=(12,0,0),pb=(-12,0,0))),('Bate',3,dict(c=(22,-14,0),bz=(0,0,-18),bd=(-14,0,0),caj=(4,0,0),be=(26,0,-10),c1=(-16,8,0),c2=(-16,8,0),pa=(-22,0,0),pb=(18,0,0),rabo=(-20,0,0)),'bate'),('Segura embaixo',5,dict(c=(24,-14,0),bz=(0,0,-18),bd=(-12,0,0),caj=(4,0,0),be=(28,0,-10),c1=(-18,8,0),c2=(-18,8,0),pa=(-22,0,0),pb=(18,0,0),rabo=(-24,0,0))),('Volta',8,{})]); return an(o,repete=False,nomes=n,marcas=dict(acerta=n[3][1]+2))
FIM3=dict(c1=(0,-10,8,6.4,1.6,0),c2=(0,10,-8,-6.4,1.6,0),c3=(0,0,0,0,-8.2,0,22.))
def esq_tres():
    tre=lambda j:dict(c=(16+2*(-1)**j,3*(-1)**j,0),be=(-34,0,24),bd=(10,0,0),c1=(8,-3*(-1)**j,2+j*.6,.5*j,0,0),c2=(8,-3*(-1)**j,-2-j*.6,-.5*j,0,0),c3=(20,0,0,0,-.6*j,-.5,4+j*1.2))
    o,n=esq_seq([('Pouca vida',0,{}),('Curva-se',9,dict(c=(18,0,0),be=(-34,0,24),bd=(10,0,0),c1=(10,0,0),c2=(10,0,0)))]+[('Treme: algo empurra de dentro' if j==0 else 'treme',2,tre(j)) for j in range(8)]+[('As cabeças abrem espaço',5,dict(c=(4,0,0),be=(-20,0,10),c1=(6,-10,12,6.4,1.6,0),c2=(6,10,-12,-6.4,1.6,0),c3=(24,0,0,0,-6,0,17.))),('Nasce a terceira cabeça',4,dict(c=(-12,0,0),be=(26,0,-46),bd=(-6,0,0),bz=(0,0,30),c1=(-10,-16,14,6.8,1.4,0),c2=(-10,16,-14,-6.8,1.4,0),c3=(-24,0,0,0,-8.6,0,24.),rabo=(20,0,0)),'solta'),('Urro das três',12,dict(c=(-13,0,0),be=(28,0,-48),bd=(-4,0,0),bz=(0,0,34),c1=(-12,-18,15,6.8,1.4,0),c2=(-12,18,-15,-6.8,1.4,0),c3=(-27,0,0,0,-8.5,0,23.),rabo=(24,0,0))),('Pronto para virar o Wither',8,FIM3)]); return an(o,repete=False,nomes=[n[0],n[1],n[2],n[10],n[11],n[12],n[13]],marcas=dict(nasce_no_quadro=n[11][1],vira_wither_no_quadro=len(o)-1),obs='a parte c/c3 fica escondida no peito (escala 0,05) até aqui. O último quadro é a pose do Wither Boss (cabeça grande no meio): trocar de criatura nele, com o clarão')
A_=dict(
 barbaro_meia_lua=dict(andar=lambda:anda_barbaro('barbaro_meia_lua')),barbaro_martelao=dict(andar=lambda:anda_barbaro('barbaro_martelao')),barbaro_duplo_gancho=dict(andar=lambda:anda_barbaro('barbaro_duplo_gancho')),
 piglin_facao=dict(andar=lambda:anda_piglin('piglin_facao')),piglin_presa=dict(andar=lambda:anda_piglin('piglin_presa')),piglin_zumbi=dict(andar=anda_zumbi),
 hoglin=dict(andar=lambda:anda4('hoglin'),investida_aviso=hoglin_aviso,investida_corrida=galope,investida_arremesso=hoglin_joga,investida_batida=hoglin_bate,tonto=hoglin_tonto),
 zoglin=dict(andar=lambda:anda4('zoglin',22,19),ataque=zoglin_ataque,cair=zoglin_cair,levantar=zoglin_levantar),
 strider=dict(andar=anda_strider),blaze=dict(flutuar=blaze_flutua,soco=blaze_soco,solta_anel=blaze_anel,cair_sem_chamas=blaze_cai),
 cubo_de_magma=dict(pulo=cubo_pulo,soco_no_chao=cubo_soco,divisao=cubo_divide,nascer=cubo_nasce),
 esqueleto_wither=dict(andar=anda_esq,batida_do_cajado=esq_cajado,terceira_cabeca=esq_tres))
_m={}
def faz(b,a):
    if (b,a) not in _m: _m[b,a]=A_[b][a]()
    return _m[b,a]
# ---------------------------------------------------------------- medidas: o que uma peça entra na outra a mais do que no desenho parado, e o chão
def G_(*pref): return lambda n:any((n+'/').startswith('/'+q+'/') for q in pref)
so_=lambda q:(lambda n:n=='/'+q)
PARES_={'barbaro':[('arma direita x tronco e cabeça',G_('c/b-1/mao'),lambda n:n=='/c' or n.startswith('/c/cabeca')),('arma esquerda x tronco e cabeça',G_('c/b1/mao'),lambda n:n=='/c' or n.startswith('/c/cabeca')),('armas x pernas',G_('c/b-1/mao','c/b1/mao','c/mao'),G_('pd','pe')),('martelo x tronco e cabeça',G_('c/mao'),lambda n:n=='/c' or n.startswith('/c/cabeca')),('arma x arma',G_('c/b-1/mao'),G_('c/b1/mao')),('perna x perna',G_('pd'),G_('pe')),('braços x pernas',lambda n:n in('/c/b-1','/c/b1'),G_('pd','pe'))],
 'piglin_':[('arma x corpo',G_('raiz/c/t/b1/mao'),lambda n:not n.startswith('/raiz/c/t/b1')),('braços x pernas',lambda n:n in('/raiz/c/t/b1','/raiz/c/t/b2'),G_('raiz/pd','raiz/pe')),('braços x tronco',lambda n:n in('/raiz/c/t/b1','/raiz/c/t/b2'),lambda n:n in('/raiz/c/t','/raiz/c')),('perna x perna',G_('raiz/pd'),G_('raiz/pe'))],
 'piglin_zumbi':[('espada x corpo',G_('c/b1/mao'),lambda n:not n.startswith('/c/b1')),('bração x corpo e pernas',G_('c/b2'),lambda n:n=='/c' or n[:3] in('/pd','/pe') or n.startswith('/c/cabeca')),('braço x pernas',so_('c/b1'),G_('pd','pe')),('perna x perna',G_('pd'),G_('pe'))],
 'hoglin':[('cabeça x patas',G_('cabeca'),G_(*Q4)),('cabeça x corpo e crista',G_('cabeca'),G_('c')),('pata x pata',G_('fd','td'),G_('fe','te')),('frente x trás',G_('fd','fe'),G_('td','te'))],
 'zoglin':[('cabeça x patas',G_('cabeca'),G_(*Q4)),('cabeça x corpo e costelas',G_('cabeca'),G_('c')),('pata x pata',G_('fd','td'),G_('fe','te')),('frente x trás',G_('fd','fe'),G_('td','te')),('costelas x patas',G_(*COST),G_(*Q4))],
 'strider':[('patas entre si',G_('a','c_2'),G_('b','d')),('mesma lateral',G_('a','b'),G_('c_2','d'))],
 'blaze':[('punhos x corpo',G_('c/pud','c/pue'),lambda n:not n.startswith('/c/pu') and not n.startswith('/c/sol') and not n.startswith('/c/a2')),('punhos x roda',G_('c/pud','c/pue'),G_('c/sol')),('punhos x varas',G_('c/pud','c/pue'),G_('c/a2')),('punho x punho',G_('c/pud'),G_('c/pue'))],
 'cubo_de_magma':[('punhos x corpo',lambda n:'/pu' in n or '/ab' in n,so_('raiz/c')),('punho x punho',G_('raiz/b-1'),G_('raiz/b1')),('braços x pernas',G_('raiz/b-1','raiz/b1'),G_('raiz/p-1','raiz/p1'))],
 'esqueleto_wither':[('cajado x corpo',lambda n:'/caj' in n,lambda n:'/bz' not in n and '/be' not in n),('cajado x braço esquerdo',lambda n:'/caj' in n,G_('c/be')),('cabeça x cabeça',G_('c/c1'),G_('c/c2')),('cabeças x terceira',G_('c/c1','c/c2'),G_('c/c3')),('braços x tronco',G_('c/be','c/bz/bd'),so_('c'))]}
def pares(b): return PARES_.get(b) or PARES_['barbaro' if b.startswith('barbaro') else 'piglin_']
def mede(b):
    par=pares(b); r0=[cruza2(BASE[b],fa,fb) for _,fa,fb in par]; ch=limites(BASE[b],0,0)[1][1]
    for a in A_[b]:
        d=faz(b,a); ps=d['poses']; k=len(ps); y=[limites(p,0,0)[1][1] for p in ps]; s=[]
        for (nm,fa,fb),z in zip(par,r0):
            v=[cruza2(ps[i],fa,fb)-z for i in range(0,k,2)]; j=int(np.argmax(v))
            if v[j]>.5: s.append('%s +%.0f (q. %d)'%(nm,v[j],2*j))
        fu=max(y)-ch; quem=''
        if fu>.3: q=ps[int(np.argmax(y))]; quem=' fura: '+', '.join(sorted({n for n,o,R,p,t in caixas2(q) if min(t)>.05 and (o[1]+((p+CANTOS*t)@R.T)[:,1]).max()>ch+.3})[:5])
        J=[{n:R@(p+t/2)+o for n,o,R,p,t in caixas2(q)} for q in ps]; sal=[max(np.linalg.norm(J[i+1][n]-J[i][n]) for n in J[i]) for i in range(k-1)]; laco=max(np.linalg.norm(J[0][n]-J[-1][n]) for n in J[0]) if d['repete'] else 0
        print(b,a,'quadros',k,'%.1fs'%(k*d['ms']/1000),'chão %.1f..%.1f (parado %.1f, mais fundo no q. %d)'%(min(y),max(y),ch,int(np.argmax(y)))+quem,'maior passo %.0f'%max(sal),'emenda %.0f'%laco if d['repete'] else '','| ATRAVESSA: '+'; '.join(s) if s else '| nada atravessa',sep=' ',flush=True)
# ---------------------------------------------------------------- GIFs
def piso(desl=0.,onda=None,n=7,y=24.6,lado=16):
    o=[]; cs=['#6e3a3c','#5d3033','#653538']; g=np.random.default_rng(3)
    for i in range(-n,n+1):
        for j in range(-n,n+1):
            z=j*lado+(desl%(lado*3)); r=np.hypot(i*lado,z); h=0; col=cs[(i+j)%3]
            if onda is not None and abs(r-onda)<11: h=6*(1-abs(r-onda)/11); col='#d9691e'
            o.append(dict(K(liso(col),lado,1,lado,0,0,0,so=('cima','frente','tras','dir','esq') if h else ('cima',)),p=(i*lado-lado/2,-h,z-lado/2),t=(lado,1+h,lado)))
    return P('piso',(0,y,0),(0,0,0),o)
"""roteiro de cada GIF: (título, bicho, animação, vezes)"""
ROT={'barbaro':[('Bárbaro, Meia-lua: andar','barbaro_meia_lua','andar',2),('Bárbaro, Martelão: andar','barbaro_martelao','andar',2),('Bárbaro, Duplo e Gancho: andar','barbaro_duplo_gancho','andar',2)],'piglin':[('Piglin, Facão: andar','piglin_facao','andar',3),('Piglin, Presa: andar','piglin_presa','andar',3)],'piglin-zumbi':[('Piglin Zumbi: andar','piglin_zumbi','andar',2)],
 'hoglin':[('Investida: aviso','hoglin','investida_aviso',1),('Investida: corrida','hoglin','investida_corrida',3),('Investida: arremesso','hoglin','investida_arremesso',1),('Se errar: corrida','hoglin','investida_corrida',2),('Bate na parede','hoglin','investida_batida',1),('Tonto, 3 segundos','hoglin','tonto',1)],
 'zoglin':[('Ataque','zoglin','ataque',1),('Cair','zoglin','cair',1),('No chão','zoglin','cair!',14),('Levantar','zoglin','levantar',1)],'strider':[('Os dois lugares','strider','andar*',2)],
 'blaze':[('Socos','blaze','soco',1),('Solta o anel','blaze','solta_anel',1),('Sem chamas','blaze','cair_sem_chamas',1),('Caído e fraco','blaze','cair_sem_chamas!',12)],'cubo-de-magma':[('Pulo','cubo_de_magma','pulo',1),('Soco no chão','cubo_de_magma','soco_no_chao',1),('Divisão em 4','cubo_de_magma','divisao',1),('Os 4 menores','cubo_de_magma','nascer*',1)],
 'esqueleto-wither':[('Batida do cajado','esqueleto_wither','batida_do_cajado',1),('Nasce a terceira cabeça','esqueleto_wither','terceira_cabeca',1)]}
def cenas(r):
    pos=0.; fr=[]
    for tit,b,a,x in ROT[r]:
        if a.endswith('!'): p=faz(b,a[:-1])['poses'][-1]; fr+=[(tit,p,pos,None,None)]*x; continue
        d=an(anda_strider(sela=True)['poses'],vel=anda_strider()['vel']) if a=='andar*' else faz(b,a.strip('*')); K_=len(d['poses'])
        if a=='nascer*':
            for i,p in enumerate(d['poses']+[d['poses'][-1]]*8):
                f,h=d['desl'][min(i,K_-1)]; e=1.973; q=[]
                for j,(sx,sz) in enumerate(((1,1),(-1,1),(1,-1),(-1,-1))): w=dict(copia(p)[0]); w['n']='m%d'%j; w['s']=w.get('s',1)*.5; yo=24-(24-w['p'][1])*.5; w['p']=(sx*(5+f*.7*16/e),yo-h*16/e,sz*(5+f*.7*16/e)); q.append(w)
                fr.append((tit,q,pos,None,None))
            continue
        for rep in range(x):
            for i,p in enumerate(d['poses']):
                nm=[n for n,q in d['nomes'] if q<=i]; on=None; q=p; ds=0
                if a=='soco_no_chao' and i>=d['marcas']['onda_no_quadro']: on=8+(i-d['marcas']['onda_no_quadro'])*6.
                if d['desl'] is not None: f,h=d['desl'][i]; q=copia(p); [w.update(p=(w['p'][0],w['p'][1]-h*16/1.973,w['p'][2])) for w in q]; ds=f*16/1.973
                fr.append((tit,q,pos+ds,nm[-1] if nm else None,on)); pos+=d['vel']
    return fr
def gif(r,L=(430,410),yaws=(32,90),m=6):
    fr=cenas(r); es=[]; am=fr[::max(1,len(fr)//24)]
    for y in yaws: b=[limites(f[1],y,12) for f in am]; mn=np.min([q[0] for q in b],0); mx=np.max([q[1] for q in b],0); es.append((((mn[0]+mx[0])/2,(mn[1]+mx[1])/2),min((L[0]-16)/(mx[0]-mn[0]),(L[1]-20)/(mx[1]-mn[1]))))
    e=min(q[1] for q in es); Q=[]; ch={}
    for tit,p,pos,nm,on in fr:
        im=Image.new('RGB',(len(yaws)*(L[0]+m)+m,L[1]+38),G.ESC); G.texto(ImageDraw.Draw(im),(m+2,8),tit+(' — '+nm if nm and nm[0].isupper() else ''),18,(255,210,90)); chn=[piso(pos,on)]
        if r=='blaze': chn=[piso(pos,on,y=33.6 if tit not in('Sem chamas','Caído e fraco') else 24.6)]
        for j,(y,(c,_)) in enumerate(zip(yaws,es)): im.paste(foto(p+chn,y,e,L,pitch=12,centro=c,ss=1 if len(fr)>400 else 2),(m+j*(L[0]+m),32))
        Q.append(im)
    amo=[Q[int(i)] for i in np.linspace(0,len(Q)-1,5)]; pal=Image.new('RGB',(Q[0].width,Q[0].height*5)); [pal.paste(q,(0,j*Q[0].height)) for j,q in enumerate(amo)]; pal=pal.quantize(200,dither=0); q=[x.quantize(palette=pal,dither=0) for x in Q]; q[0].save(f'{AQUI}/anim-{r}.gif',save_all=True,append_images=q[1:],duration=60,loop=0); print(r,'gif',len(Q),'quadros',flush=True); return fr,Q
def folha(r,fr,Q,arq,n=24):      # todos os quadros em miniatura, para conferir
    w,h=Q[0].size; w,h=w//2,h//2; k=6; ix=list(range(0,len(Q),max(1,len(Q)//60))); im=Image.new('RGB',(k*w,-(-len(ix)//k)*h)); [im.paste(Q[i].resize((w,h)),(a%k*w,a//k*h)) for a,i in enumerate(ix)]; im.save(arq)
def exporta_anim(bs):
    for b in bs:
        arq=f'{SAI}/animacoes/{b}.json'; j=json.load(open(arq)) if os.path.exists(arq) else {}
        if b=='esqueleto_wither':
            partes,_=converte(b,[BASE[b]]); m=json.load(open(f'{SAI}/modelos/{b}.json')); next(p for p in partes if p['nome']=='c/c3')['escondida']=True; m['partes']=partes; m['nome']='Esqueleto Wither, cajado A, com a terceira cabeça escondida no peito (c/c3)'; open(f'{SAI}/modelos/{b}.json','w').write(modelo_txt(m))
        if b=='strider':
            m=json.load(open(f'{SAI}/modelos/{b}.json')); m['assentos']=dict(explicacao='quadril do jogador sentado, no espaço da parte c (acompanha o balanço); pernas para a frente',lugares=[dict(nome=n,ponto=list(p)) for n,p in ASS],em_blocos=[dict(nome=n,x=round(-p[0]/16,3),altura=round((24-(-14+p[1]))/16,3),frente=round(-p[2]/16,3)) for n,p in ASS],esconder_com_sela=['c/il/za','c/il/zb','c/il/zd']); open(f'{SAI}/modelos/{b}.json','w').write(modelo_txt(m))
        for a in A_[b]:
            d=faz(b,a); q,_=E.anima(d,BASE[b]); q['repete']=d['repete']; q['marcas']=d['marcas']
            if d['vel']: q['velocidade_sem_escorregar']=dict(blocos_por_segundo=round(d['vel']/16*(1.973 if b=='cubo_de_magma' else 1)*1000/d['ms'],2),explicacao='nesta velocidade o pé não patina; tocar mais rápido ou devagar na proporção da velocidade real')
            if d['desl'] is not None: q['deslocamento_em_blocos']=dict(explicacao='[frente, altura] por quadro; é da entidade, não do modelo',valores=[r4(v) for v in d['desl']])
            if d['obs']: q['observacao']=d['obs']
            j[a]=q
        open(arq,'w').write('{\n'+',\n'.join(json.dumps(k)+':'+json.dumps(v,ensure_ascii=False,separators=(',',':')) for k,v in j.items())+'\n}\n')
        pior=0
        for a in A_[b]:
            ps=faz(b,a)['poses']
            for z in sorted({0,len(ps)//4,len(ps)//2,len(ps)*3//4,len(ps)-1}):
                e=cabe(ps[z],(300,300),(35,)); mn,mx=limites(ps[z],35); c=((mn[0]+mx[0])/2,(mn[1]+mx[1])/2); pior=max(pior,difere(foto(ps[z],35,e,(300,300),centro=c,ss=1),foto(le(b,None,a,z),35,e,(300,300),centro=c,ss=1)))
        print('exportado',b,list(j),'prova: diferença %.2f%%'%pior,flush=True)
CHAVE=[('Hoglin','hoglin',[('investida_aviso',21,'Raspa o casco: AVISO'),('investida_corrida',2,'Corre'),('investida_arremesso',4,'Joga para o alto'),('investida_batida',2,'Errou: bate na parede'),('tonto',8,'Tonto, 3 segundos')]),
 ('Zoglin','zoglin',[('ataque',11,'Abre as costelas: AVISO'),('ataque',15,'Rasga: ACERTO'),('cair',25,'Cai, sem fogo'),('levantar',9,'Treme e reacende'),('levantar',32,'Ruge, segunda vida')]),
 ('Blaze','blaze',[('soco',12,'Arma o punho: AVISO'),('soco',15,'Soco: ACERTO'),('solta_anel',15,'Roda acelera: AVISO'),('solta_anel',18,'Solta o anel'),('cair_sem_chamas',26,'Sem chamas: caído')]),
 ('Cubo de Magma','cubo_de_magma',[('pulo',11,'Encolhe: AVISO'),('pulo',20,'No alto'),('pulo',30,'Esmaga: ACERTO'),('soco_no_chao',13,'Ergue os punhos: AVISO'),('soco_no_chao',18,'Soca o chão: ACERTO')]),
 ('Esqueleto Wither','esqueleto_wither',[('batida_do_cajado',12,'Ergue o cajado: AVISO'),('batida_do_cajado',15,'Bate: ACERTO'),('terceira_cabeca',22,'Algo empurra de dentro'),('terceira_cabeca',40,'Nasce a terceira cabeça'),('terceira_cabeca',54,'Pronto para virar o Wither')])]
def prancha():
    L=(330,300); m=8; im=Image.new('RGB',(5*(L[0]+m)+m,46+5*(L[1]+58)),G.ESC); G.texto(ImageDraw.Draw(im),(m,8),'Golpes dos mutantes do Nether: quadros principais',28)
    for i,(t_,b,fs) in enumerate(CHAVE):
        y=46+i*(L[1]+58); G.texto(ImageDraw.Draw(im),(m,y),t_,22,(255,210,90)); ps=[faz(b,a)['poses'][q] for a,q,_ in fs]; e=min(cabe(p,L,(32,)) for p in ps)
        for j,((a,q,n),p) in enumerate(zip(fs,ps)):
            x=m+j*(L[0]+m); mn,mx=limites(p,32); im.paste(foto(p+[piso(0,14. if n.startswith('Soca') else None,y=33.6 if b=='blaze' and a!='cair_sem_chamas' else 24.6)],32,e,L,centro=((mn[0]+mx[0])/2,(mn[1]+mx[1])/2)),(x,y+52)); G.texto(ImageDraw.Draw(im),(x,y+30),n,15,(120,230,140) if 'AVISO' in n else (255,140,110) if 'ACERTO' in n else (225,225,225))
    im.save(f'{AQUI}/animacoes-nether.png')
if __name__=='__main__':
    bs=[b for b in ARG if b in A_] or list(A_); rs=[r for r in ARG if r in ROT] or list(ROT)
    if 'mede' in ARG: [mede(b) for b in bs]
    if 'exporta' in ARG: exporta_anim(bs)
    if 'prancha' in ARG: prancha()
    if 'gif' in ARG:
        for r in rs: fr,Q=gif(r); folha(r,fr,Q,os.environ['X']+f'/folha-{r}.png')
