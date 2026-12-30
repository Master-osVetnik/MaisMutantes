"""Golem de Ferro F (Quatro Apoios) com mãos novas. Corpo, rosto e postura são os de golem.f; aqui mudam só as mãos e o antebraço.
maos: 1 Nós dos Dedos, 2 Coluna, 3 Mão Aberta. poses: parado, andando, erguido, batendo. K: tamanho (1 = 3,2 blocos); a pele é refeita, os pixels não esticam."""
from golem import *
def _claro(face,w,h,rng):
    m=np.zeros((h,w,3))+cor(CLARO); riscos(m,w,h,rng,(CINZA,BRANCO,CINZA,'#cdb8aa'),.09); yy=np.mgrid[0:h,0:w][0]
    if face not in('cima','baixo'): m*=(1.02-.10*yy/max(1,h-1))[...,None]
    m*=gerar.LUZ[face]**.45*(1+np.array([[rng.uniform(-.018,.018) for _ in range(w)] for _ in range(h)])[...,None]); return np.dstack([np.clip(m,0,255),np.full((h,w),255.)])
DESENHO['claro']=_claro
def _no(face,w,h,rng):
    """um dedo dobrado: sombra na beira, para se separar do vizinho sem vão nem risco preto"""
    a=_claro(face,w,h,rng)
    if face in('frente','baixo','cima'): a[:,0,:3]=a[:,0,:3]*.35+cor('#8d6e5f')*.65
    if face=='frente': a[0,:,:3]=np.minimum(255,a[0,:,:3]*1.06); a[h-1,:,:3]*=.9
    return a
DESENHO['no']=_no
# corpo, rosto e vinhas iguais aos do F aprovado: guarda a pele dele e reaproveita em toda peça igual
_guarda={}; _pin=gerar.pinta
def _grava(m,fa,w,h,r): a=_pin(m,fa,w,h,r); _guarda[m,fa,w,h]=a.copy(); return a
gerar.pinta=_grava; F0=pronto('ferro_f',f())
gerar.pinta=lambda m,fa,w,h,r: _guarda[m,fa,w,h].copy() if (m,fa,w,h) in _guarda else _pin(m,fa,w,h,r)
# cada mão, em MAOS: altura do pulso ao chão, largura e fundo do antebraço, giro para dentro. Eixos: y desce para o chão, -z frente; s=lado
def mao1(n,p,R,s):
    """gorila: punho fechado virado para dentro, apoiado nos nós dos dedos; os do meio são maiores; polegar dobrado por dentro"""
    d=[C(-8+4*i,(3,2,2,3)[i],(-9,-10,-10,-9)[i],4,(7,8,8,7)[i],9,'no') for i in range(4)]
    return N(n,p,R,[C(-7.5,-5,-7,15,12,13,'claro'),*d,C(-7,5,-1,14,5,8,'claro')],N(n+'_pol',p+R@np.array((-8.5*s,-1,-3.)),R@R_(28,0,0),[C(-2,-2,-7,4,5,10,'claro')]))
def mao2(n,p,R,s):
    """sem dedos: o antebraço engrossa e termina reto, como o braço do golem do jogo"""
    v=(('esq',.5,0,.7),) if s>0 else ()
    return N(n,p,R,[C(-8.5,-4,-8.5,17,17,17,pele('braco',v))])
def mao3(n,p,R,s):
    """mão aberta: três dedos grossos deitados no chão e um polegar para dentro"""
    def dedo(i,x,z,yaw,l=8,w=6):
        Y=R@R_(0,yaw,0); Q=Y@R_(26,0,0); b=p+R@np.array((x,2.5,z)); q=R.T@(b-p+Q@np.array((0,0,-l+1.5))); pt=p+R@np.array((q[0],7.5,q[2]))
        return N(f'{n}_d{i}',b,Q,[C(-w/2,-3,-l,w,6,l+2,'claro')],N(f'{n}_p{i}',pt,Y,[C(-w/2,-2.5,-6,w,5,8,'claro')]))
    return N(n,p,R,[C(-8,-5,-6,16,15,13,pele('braco'))],*[dedo(i,x,-4,y) for i,(x,y) in enumerate(((-5.4,20),(0,0),(5.4,-20)))],dedo(3,-6*s,2,72*s,6,5))
MAOS={1:(mao1,10,13,13,20),2:(mao2,13,15,15,0),3:(mao3,10,13,13,6)}
def golem_f(qual,pose='parado',K=1):
    fm,alt,la,fa,gira=MAOS[qual]; pe=pose=='erguido'
    if pe: T=N('corpo',(0,8,10),R_(8,0,0),[])
    elif pose=='batendo': T=N('corpo',(0,7,13),R_(50,0,0),[])
    else: T=N('corpo',(0,7,13),R_(40,0,0),[])
    T['c']=[C(-14,-33,-9,28,20,19,pele('corpo',(('frente',.3,0,1),('tras',.3,0,1),('tras',.62,0,.75),('cima',.3,0,1),('dir',.5,0,.7)))),C(-9,-14,-7,18,15,14,pele('liso',(('tras',.5,0,.8),)))]
    cab=cabeca(loc(T,(0,-31 if pe else -27,-4 if pe else -7)),R_(-6 if pe else 6,0,0),14,17)
    fs=[cab]; 
    for s,l in((-1,'d'),(1,'e')):
        om=loc(T,(18.5*s,-26,0)); vv=(('esq',.5,0,.9),('frente',.6,0,.6),('cima',.5,0,1)) if s>0 else (); Rp=R_(0,s*gira,0); fr=(0,0,-1)
        chao=24-alt
        if pose=='parado': pu=np.array((21*s,chao,-15+(3 if s>0 else -2.)))
        elif pose=='andando': pu=np.array((21*s,chao,-4.)) if s>0 else np.array((21*s,chao-5,-24.)); Rp=Rp if s>0 else R_(0,s*gira,0)@R_(-14,0,0)
        elif pose=='batendo': pu=np.array(((13 if qual!=3 else 14)*s,chao,-30.))
        else:
            pu=np.array((24*s,-50+(2 if qual==2 else 0),-12.)); Rp=eixo((-.1*s,-.8,-.6),(0,.6,-.8)) if qual!=3 else eixo((0,-.25,-1),(-.12*s,-1,.25))
            if qual==1: Rp=Rp@R_(0,s*14,0)
        d=np.linalg.norm(pu-om)/2+.25; co=ik(om,pu,*((16,17) if pe else (max(d,9),)*2),(s,0,-.3) if pe else (s*.3,0,1))
        ma=fm('punho_'+l,pu,Rp,s)
        an=seg('ante_'+l,co,pu,la,fa,pele('braco',vv[:1]),fr,ini=3,filhos=(ma,)); br=seg('braco_'+l,om,co,12,13,pele('braco'),fr,ini=2,filhos=(an,))
        br['f'].append(N('ombro_'+l,om,T['R']@R_(0,0,s*5),[C(-7,-8,-8,14,13,16,pele('ombro',vv))])); fs.append(br)
    T['f']=fs
    topo=9 if pe else 6; zd,ze=dict(parado=(14,16),andando=(20,9),batendo=(16,14),erguido=(13,7))[pose]
    ps=[T,perna_('d',-8.5,zd,topo,10,12),perna_('e',8.5,ze,topo,10,12,vin=(('frente',.5,0,.9),('esq',.5,0,.8)))]
    if K!=1:
        def esc(k):
            k['p']=(k['p']-[0,24,0])*K+[0,24,0]
            if k['n']=='cabeca':
                w,h=2*round(14*K/2),round(17*K); q=cabeca(k['p'],k['R'],w,h); k['c']=q['c']; k['c'][0]['e']=[(e[0],e[1]+(-1 if e[1]<w/2 else 1),*e[2:]) for e in k['c'][0]['e']]; b=k['c'][1]; b['p']=(-2,b['p'][1],b['p'][2]-1); b['t']=(4,8,4)
            else:
                for c in k['c']: t=tuple(max(1,round(v*K)) for v in c['t']); c['p']=tuple((a+v/2)*K-u/2 for a,v,u in zip(c['p'],c['t'],t)); c['t']=t
            for q in k['f']: esc(q)
        for k in ps: esc(k)
    return dict(tam=(128,128),p=[conv(k) for k in ps])
