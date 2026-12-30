"""Ghast Mutante com ventosas (27/12/2026). Parte do aprovado ghast_cubo('2'): cabeça, degrau, rosto, tamanho e balanço iguais; só os tentáculos ganham ventosas."""
from ghast27 import *
from ghast27 import _k
import gerar27 as G, machadoes27
VC,VE,VM='#f29bb0','#c04c6a','#e0849c'      # as cores do Tentáculo B
def tam(g): return 3 if g>=7 else 2 if g>=5 else 1
def pontos(g,l,ultimo=False):
    """(x, y, tamanho) das ventosas de um gomo: duas fileiras nos grossos, uma nos finos"""
    s=tam(g); cols=[.5,g-s-.5] if g>=7 else [0,g-s] if g>=5 else [(g-s)//2]; passo=s+(2 if s>1 else 2); y0=2 if l>9 else 1; o=[]
    y=y0
    while y+s<=l-(0 if ultimo else 1): o+=[(int(c) if s<3 else (0 if c<1 else g-s),y,s) for c in cols]; y+=passo
    return o
def desenho(s):
    if s==3: a=np.array([[VM,VC,VM],[VC,VE,VC],[VM,VC,VM]])
    elif s==2: a=np.array([[VC,VM],[VM,VE]])
    else: a=np.array([[VE]])
    return np.array([[cor(c) for c in l] for l in a])
def pinta_v(k,pts,face):
    a=k['fs'][face].copy()
    for x,y,s in pts: a[y:y+s,x:x+s]=desenho(s)
    return dict(k,fs={**k['fs'],face:a})
def bolha(x,y,s,g,face):     # ventosa em relevo
    z=(g/2+.2)*(1 if face=='tras' else -1); m=lambda f,w,h: desenho(s) if f==face else np.array([[cor(VM)]*w]*h); return K(m,s,s,1.2,x+s/2-g/2,y,z)
def gomo(g,l,y,vis,grau,face,ultimo):
    k=cx_(g,l,y); d=int(round(-y)); pts=pontos(g,vis,ultimo) if grau else []; pts=[p for p in pts if p[1]+d+p[2]<=l]
    if not pts: return [k]
    flat=[(x,yy+d,s) for x,yy,s in pts if grau==1 or s<2]; rel=[p for p in pts if grau>=2 and p[2]>=2]
    if flat: k=pinta_v(k,flat,face)
    return [k]+[bolha(x,yy+d+y,s,g,face) for x,yy,s in rel]
def tenta_v(n,x,y,z,ang,segs,abre,curva,t,amp,fase,embute,grau,face='tras'):
    def f(i):
        if i>=len(segs): return []
        l,g=segs[i]; b=amp*(.4+.22*i); s=2*np.pi*(t-i*.11+fase); a=(-(abre if i==0 else curva[i-1] if i-1<len(curva) else 0)+b*np.sin(s),0,b*.6*np.cos(s)); e=embute if i==0 else 0; u=i==len(segs)-1
        c=gomo(g,l+(0 if u else g//2)+e,-1-e if i==0 else -g*.15,l,grau,face,u); return [P('%s_%d'%(n,i),(0,0,0) if i==0 else (0,segs[i-1][0],0),a,c,f(i+1))]
    return P(n,(x,y,z),(0,ang,0),[],f(0))
# os dois tentáculos de caça: mais compridos, finos no meio e com a ponta alargada
LONGO=((13,8),(15,7),(15,6),(15,5),(15,5),(15,5),(13,5),(12,'pa')); REPOUSO=(86,0,-20,-28,-26,-12,30,50)
def pa(grau,face):      # a ponta larga (clava da lula): 9 de largura, com duas fileiras de ventosas grandes
    k=K(gT,9,12,4,0,-.6,0); k2=K(gT,5,4,3,0,11,0); c=[k,k2]
    return c+[bolha_l(x,y,face) for y in(.6,4.3,8) for x in(-2.3,2.3)]+[bolha_l(0,11.6,face,2)]
def bolha_l(x,y,face,s=3): z=(2.2 if s==3 else 1.7)*(1 if face=='tras' else -1); return K(lambda f,w,h: desenho(s) if f==face else np.array([[cor(VM)]*w]*h),s,s,1.2,x,y,z)
def longo(n,x,y,z,ang,angs,grau=3,t=0,fase=0,amp=4,gira=0):
    def f(i):
        if i>=len(LONGO): return []
        l,g=LONGO[i]; b=amp*(.4+.14*i); s=2*np.pi*(t-i*.11+fase); a=(-angs[i]+b*np.sin(s),0,b*.4*np.cos(s)); e=4 if i==0 else 0
        c=[] if g=='pa' else gomo(g,l+g//2+e,-1-e if i==0 else -g*.15,l,2,'tras',False); return [P('%s_%d'%(n,i),(0,0,0) if i==0 else (0,LONGO[i-1][0],0),a,c,[P('%s_pa'%n,(0,0,0),(0,gira,0),pa(grau,'tras'))] if g=='pa' else f(i+1))]
    return P(n,(x,y,z),(0,ang,0),[],f(0))
LADO={0:-32,10:32}
def ghast_v(grau,t=0,ataca=False,agarra=None):
    """grau 0: igual ao aprovado; 1: só textura; 2: relevo; 3: relevo e dois tentáculos de caça no lugar dos dois da frente. agarra: {0: (ângulo lateral, ângulos), 10: ...}"""
    base=dict(ghast_cubo('2',t,ataca>0,False)[0]); base['r']=(-6*float(ataca),0,0); ab=8*float(ataca); k_=40/36; q=[]
    for i,GR in enumerate((-32,-60,-88,-116,-146,180,146,116,88,60,32)):
        a=np.radians(180+GR); k=i%2==0; r=min(15.5/max(abs(np.sin(a)),abs(np.cos(a))),18.5)*k_; x,z=np.sin(a)*r,np.cos(a)*r
        if grau==3 and i in LADO:
            an=(180+np.degrees(a),tuple(np.array(REPOUSO)+(np.array((0,12,10,2,-4,-10,-6,0)) if ataca else 0))) if agarra is None else agarra[i]; q.append(longo('t%d'%i,x,8,z,an[0],an[1],3,t,i*.17,4 if agarra is None else 0,0 if agarra is None else an[2])); continue
        q.append(tenta_v('t%d'%i,x,8 if k else 8.5,z,180+np.degrees(a),((13,8),(14,7),(14,6),(12,5),(10,4),(8,3)) if k else ((12,6),(12,5),(11,4),(9,3)),(52 if k else 34)+ab,(-26,-20,-12,4,8) if k else (-18,-14,4),t,4,i*.17,4,grau))
    q+=[tenta_v('d%d'%i,x*8,10,z*7,0,((11,5),(10,4),(9,3)),0,(3,3),t,4,i*.3,0,grau,'tras' if z<=0 else 'frente') for i,(x,z) in enumerate(((-1,-1),(1,-1),(0,0),(-1,1),(1,1)))]
    return [dict(base,f=q)]
def conta(ps): return sum(len(p['c'])+conta(p['f']) for p in ps)
# ---------------------------------------------------------------- agarrão: os ângulos são achados para a ponta chegar ao alvo
def raiz(i): a=np.radians(180+LADO[i]); r=min(15.5/max(abs(np.sin(a)),abs(np.cos(a))),18.5)*40/36; return np.array([np.sin(a)*r,8,np.cos(a)*r])
Ls=np.array([q[0] for q in LONGO],float); Ls[-1]=6      # até o meio da pá
def cadeia(th):      # th: ângulo de cada gomo (0 = para baixo, 90 = para a frente). Pontos no plano do tentáculo
    r=np.radians(th); return np.cumsum(np.sin(r)*Ls,-1),np.cumsum(np.cos(r)*Ls,-1)
SORTE=np.random.default_rng(7)
def alcanca(i,alvo,fim,ant=None):
    """ângulos para a ponta chegar ao alvo sem entrar na cabeça (cubo de 40 de lado, de y=-29 a 10) nem dobrar demais"""
    o=raiz(i); d=alvo-o; u=np.hypot(d[0],d[2]); dr=np.array([d[0],d[2]])/u; n=len(Ls); x0=np.array(ant if ant is not None else np.linspace(86,fim,n),float); x0[-1]=fim; best=x0; sg=30 if ant is None else 16
    for it in range(40):
        c=best+SORTE.normal(0,sg,(1500,n))@SUAVE; c[0]=best; c[:,-1]=fim; c[:,0]=np.clip(c[:,0],40,92); U,V_=cadeia(c); e=np.hypot(U[:,-1]-u,V_[:,-1]-d[1]); dob=np.abs(np.diff(c,axis=1))
        m=[(U,V_)]+[((U[:,1:]+U[:,:-1])/2,(V_[:,1:]+V_[:,:-1])/2)]; pen=0
        for a,b in m: X_,Z_,Y_=o[0]+a*dr[0],o[2]+a*dr[1],o[1]+b; pen=pen+np.clip(np.minimum.reduce([25-abs(X_),25-abs(Z_),14-Y_]),0,None).sum(1)
        k=5*e+6*pen+.35*np.clip(dob-58,0,None).sum(1)+.0006*(dob**2).sum(1)+(0 if ant is None else .006*abs(c-x0).sum(1)); best=c[k.argmin()]; sg*=.86
    U,V_=cadeia(best); return np.degrees(np.arctan2(-d[0],-d[2])),best,float(np.hypot(U[-1]-u,V_[-1]-d[1])),float(pen[k.argmin()])
SUAVE=np.exp(-.5*(np.subtract.outer(np.arange(len(Ls)),np.arange(len(Ls)))/1.1)**2); SUAVE/=np.sqrt((SUAVE**2).sum(0))
def steve(p,r=(0,0,0),susto=0):
    s='steve'; q=P('st',tuple(p),r,[B(s,(0,0),-4,-8,-4,8,8,8),B(s,(16,16),-4,0,-2,8,12,4)],[P('a',(-5,2,0),(-150*susto,0,-14*susto),[B(s,(40,16),-3,-2,-2,4,12,4)]),P('b',(5,2,0),(-150*susto,0,14*susto),[B(s,(32,48),-1,-2,-2,4,12,4)]),P('d',(-1.9,12,0),(18*susto,0,0),[B(s,(0,16),-2,0,-2,4,12,4)]),P('e',(1.9,12,0),(-18*susto,0,0),[B(s,(16,48),-2,0,-2,4,12,4)])]); q['s']=1/2.677/.9375*.94; return q
CHAO=66; S_=1/2.677      # altura do chão e escala do jogador ao lado do Ghast
def agarrao():
    """espera, recolhe, dispara, fecha, ergue até o rosto, sacode, solta e volta. As pontas ficam uma de cada lado do jogador, com as ventosas viradas para ele"""
    pes=lambda y:y-24*S_; J0=np.array([0,pes(CHAO),-62.]); J1=np.array([0,-3,-68.]); sm=lambda u:u*u*(3-2*u); fr=[]; seqs=[('Espera',5),('Recolhe',8),('Dispara',4),('Fecha',4),('Ergue',10),('Sacode',10),('Solta',4),('Volta',9)]; N_=sum(k for _,k in seqs); erros={}; ant={0:None,10:None}
    lado={i:np.sign(raiz(i)[0]) for i in(0,10)}; rest={}
    for i in(0,10): a=np.degrees(np.arctan2(-raiz(i)[0],-raiz(i)[2])); rest[i]=(a,np.cumsum(REPOUSO).astype(float),0.)
    pega=lambda l,J,ab=0:J+np.array([l*(3+2.9+ab),13*S_,0]); RE=lambda l:np.array([l*56,-22,-58.])
    def quadro(n,J,su,rr,ata,fim,alvo=None,mist=None,gk=1.):
        t=len(fr)/N_; ag={}
        for i in(0,10):
            l=lado[i]
            if alvo is None: ag[i]=rest[i]
            else:
                w=rot((-6*ata,0,0)).T@(alvo(l)-np.array([0,1.5*np.sin(2*np.pi*t),0])); an,th,e,pn=alcanca(i,w,fim,ant[i]); ant[i]=th; erros[n]=max(erros.get(n,(0,0)),(round(e,1),round(pn,1))); v=rot((0,an,0)).T@np.array([-l,0,0]); g=np.degrees(np.arctan2(v[0],v[2])); g=(g+180)%360-180; ag[i]=(an,th,g*gk)
                if mist is not None: r=rest[i]; ag[i]=(r[0]+(((an-r[0])+180)%360-180)*mist,r[1]+(th-r[1])*mist,ag[i][2]*mist)
        q={i:(a,tuple(np.diff(np.concatenate([[0],th]))),g) for i,(a,th,g) in ag.items()}; fr.append((n,ghast_v(3,t,ata,q)+[steve(J,rr,su)]))
    for n,k in seqs:
        for j in range(k):
            u=sm((j+1)/k); c=(0,180,0)
            if n=='Espera': quadro(n,J0,0,c,0,30)
            if n=='Recolhe': quadro(n,J0,0,c,u,40,RE,u,0)
            if n=='Dispara': quadro(n,J0,0,c,1,40*(1-u),lambda l:RE(l)*(1-u)+pega(l,J0,14)*u,None,u)
            if n=='Fecha': quadro(n,J0,u,c,1,0,lambda l:pega(l,J0,14*(1-u)))
            if n=='Ergue': J=J0*(1-u)+J1*u+np.array([0,0,-14*np.sin(np.pi*u)]); quadro(n,J,1,c,1,0,lambda l:pega(l,J))
            if n=='Sacode': w=np.sin(j*np.pi*2/5); J=J1+np.array([6*w,0,0]); quadro(n,J,1,(0,180,0),1,0,lambda l:pega(l,J))
            if n=='Solta': quadro(n,J1+np.array([0,(J0-J1)[1]*((j+1)/k)**2,0]),1,c,1,0,lambda l:pega(l,J1,14*u))
            if n=='Volta': quadro(n,J0+np.array([0,0,J1[2]-J0[2]]),0,c,1-u,0,lambda l:pega(l,J1,14),1-u,1)
    print('agarrão, por fase: (erro da ponta, entrada na cabeça)',erros,'quadros',len(fr)); return fr
if __name__=='__main__':
    import sys
    m=14; T=[('Aprovado',0),('1. Discreto: só na textura',1),('2. Em relevo',2),('3. Mais lula: relevo e dois tentáculos de caça',3)]; L=(420,470)
    if 'p' in sys.argv:
        dif=np.abs(np.array(foto(ghast_v(0,.1),30,4,(500,500))).astype(int)-np.array(foto(ghast_cubo('2',.1),30,4,(500,500)))).max(); print('grau 0 x aprovado, diferença',dif)
        V_=[('De frente',0,0,0),('Três quartos',35,10,0),('Por baixo, como o jogador vê',20,-42,0),('Atacando',30,-8,1),('Atacando, por baixo',0,-50,1)]; ps={(g,a):ghast_v(g,.1,bool(a)) for _,g in T for a in(0,1)}; b0=conta(ps[0,0]); e=min(cabe(p,L,(y,),pi) for (g,a),p in ps.items() for _,y,pi,aa in V_ if aa==a)
        W=5*(L[0]+m)+m; im=Image.new('RGB',(W,64+4*(L[1]+44)),G.ESC); d=ImageDraw.Draw(im); G.texto(d,(m,10),'Ghast Mutante com ventosas: 3 graus, com o aprovado em cima',32)
        for r,(t,g) in enumerate(T):
            Y=64+r*(L[1]+44); n=conta(ps[g,0]); print(t,'caixas',n,'a mais',n-b0); G.texto(ImageDraw.Draw(im),(m,Y),f'{t}   ({n} caixas'+(f', {n-b0} a mais)' if g else ')'),22,(255,170,120) if g==0 else (120,230,140))
            for c,(vn,y,pi,a) in enumerate(V_): x=m+c*(L[0]+m); im.paste(foto(ps[g,a],y,e,L,pitch=pi),(x,Y+34)); G.texto(ImageDraw.Draw(im),(x+8,Y+38),vn,15,(255,255,255),False)
        im.save(f'{AQUI}/ghast-ventosas.png')
    if 'g' in sys.argv:
        fr=agarrao(); L=(620,620); yaw,pi=24,-4; e=min((L[0]-20)/170,(L[1]-20)/150); c=None
        b=[limites(p,yaw,pi) for _,p in fr]; mn=np.min([q[0] for q in b],0); mx=np.max([q[1] for q in b],0); c=((mn[0]+mx[0])/2,(mn[1]+mx[1])/2); e=min((L[0]-16)/(mx[0]-mn[0]),(L[1]-16)/(mx[1]-mn[1])); fs=[foto(p,yaw,e,L,pitch=pi,centro=c) for _,p in fr]
        pal=Image.new('RGB',(L[0]*3,L[1])); [pal.paste(fs[i],(j*L[0],0)) for j,i in enumerate((0,20,35))]; pal=pal.quantize(255,dither=0); q=[f.quantize(palette=pal,dither=0) for f in fs]; q[0].save(f'{AQUI}/ghast-agarrao.gif',save_all=True,append_images=q[1:],duration=80,loop=0,disposal=1)
        am=Image.new('RGB',(4*(L[0]+8),2*(L[1]+8))); [am.paste(fs[i],((j%4)*(L[0]+8),(j//4)*(L[1]+8))) for j,i in enumerate((2,12,16,20,25,32,42,48))]; am.save(os.environ['X']+'/ag.png')
