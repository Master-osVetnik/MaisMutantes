"""Itens que os mutantes do Nether soltam (27/12/2026). Cada item é uma figura (a: cores, g: grossura) que serve de ícone e de peça em 3D."""
from base27 import *
from base27 import _z,_t
import machadoes27
for _n in 'entity/wither/wither entity/skeleton/wither_skeleton item/leather item/leather_boots item/netherite_boots item/magma_cream item/blaze_rod item/bone item/netherite_sword item/trident item/shield item/nautilus_shell item/heart_of_the_sea item/nether_star item/rabbit_hide item/golden_boots item/diamond_sword item/stick item/wooden_sword'.split():
    try: TX['i_'+_n.split('/')[-1]]=np.array(Image.open(io.BytesIO(_z.read(_t+_n+'.png'))).convert('RGBA')).astype(float)
    except KeyError: pass
TX['wither']=TX['i_wither']; TX['wither_skeleton']=TX['i_wither_skeleton']
def bez(*P,n=160):
    P=np.array(P,float); t=np.linspace(0,1,n)[:,None]
    while len(P.shape)==2 and P.shape[0]>1 and P.ndim==2:
        Q=[np.repeat(p[None],n,0) for p in P]
        while len(Q)>1: Q=[Q[i]*(1-t)+Q[i+1]*t for i in range(len(Q)-1)]
        return Q[0]
def tubo(c,r,n=32):
    """c: pontos da linha do meio (x,y em pixels do ícone); r(s): raio. Devolve máscara, posição s (0 a 1), lado v (-1 a 1), raio"""
    y,x=np.mgrid[0:n,0:n]+.5; d=np.hypot(x[...,None]-c[:,0],y[...,None]-c[:,1]); k=d.argmin(2); s=k/(len(c)-1); q=np.gradient(c,axis=0); q/=np.linalg.norm(q,axis=1)[:,None]
    v=(x-c[k,0])*q[k,1]-(y-c[k,1])*q[k,0]; R=r(s); return d.min(2)<R,s,v/R,R
class Fig:
    def __init__(f,n=32): f.n=n; f.a=np.zeros((n,n,4)); f.g=np.zeros((n,n)); f.e=np.full((n,n),'',object); f.lum=np.zeros((n,n),bool); f.rg=np.random.default_rng(5)
    def poe(f,mk,pal,tom,g,esc,ruido=0,luz=False):
        for y,x in zip(*np.where(mk)):
            k=tom[y,x] if isinstance(tom,np.ndarray) else tom; k=int(np.clip(round(k+(f.rg.random()-.5)*2*ruido),0,len(pal)-1)); f.a[y,x]=cor(pal[k]); f.g[y,x]=g[y,x] if isinstance(g,np.ndarray) else g; f.e[y,x]=esc; f.lum[y,x]=luz
    def px(f,c,*ps,g=None,esc=None,luz=False):
        for x,y in ps:
            f.a[y,x]=cor(c); f.g[y,x]=g or f.g[y,x] or 2; f.lum[y,x]=luz
            if esc is not None: f.e[y,x]=esc
    def fim(f):
        v=np.pad(f.a[...,3]>0,1); b=(f.a[...,3]>0)&~(v[:-2,1:-1]&v[2:,1:-1]&v[1:-1,:-2]&v[1:-1,2:])
        for y,x in zip(*np.where(b)):
            if f.e[y,x]: f.a[y,x]=cor(f.e[y,x])
        return f.a,np.maximum(f.g,1),f.lum
red=lambda R,v:np.maximum(2*R*np.sqrt(np.clip(1-v*v,.12,1)),1.5)      # grossura de peça roliça
MARFIM=['#fffbe0','#ffefae','#ecdf98','#c9bd78','#a09358']; COURO=['#a3623c','#83492c','#6b3a22','#4a2616']; BRANCO=['#ffffff','#f1f0f1','#dedbde','#bfbac0','#9d97a0']; ALMA=['#eaffff','#8ff8f6','#2fd6db','#128fa4']; OSSOW=['#e9e8dc','#d3d1c2','#b0ad9c','#85826f']
def tentaculo():
    """gomos do tentáculo aprovado: grossos na raiz, com degrau em cada junta, e a ponta virada em gancho para puxar"""
    f=Fig(); c=np.concatenate([bez((4,28),(12,21),(15,17),(19,13)),bez((19,13),(24,7.5),(30,9),(28,15.5)),bez((28,15.5),(27,18),(24,18.5),(22.5,17.5),n=60)]); G=np.array([0,.17,.33,.49,.64,.79,1.01]); T=[4.9,4.4,3.8,3.2,2.6,1.9]
    i=lambda s:np.clip(np.searchsorted(G,s,'right')-1,0,5); mk,s,v,R=tubo(c,lambda s:np.array(T)[i(s)]); fr=(s-G[i(s)])/(G[i(s)+1]-G[i(s)])
    f.poe(mk,BRANCO,1.6-v*1.3+(fr<.2)*1.6-(fr>.8)*.5,red(R,v),'#6f6874',.45)
    f.poe(mk&(s<.022),['#8d3a44','#b85a60','#6d2831'],1+v,red(R,v),'#4f1c24',.8)                      # corte da raiz
    f.poe(mk&(s>.07)&(s<.155),COURO,1.4-v+((s*70).astype(int)%2),red(R,v)+1,'#38190d')
    return f.fim()
def bracao():
    """o braço esquerdo gigante do Piglin Zumbi: carne rosa com podre verde, casco preto na ponta e o osso de fora, que é o cabo"""
    f=Fig(); ROSA=['#ffa39c','#f08080','#d96666','#b34a50','#8f3840']; VERDE=['#7f9d48','#5f7f33','#476127']; mk,s,v,R=tubo(np.array(bez((3,29),(4.5,26),(6,24),(7.5,21))),lambda s:1.9+0*s); f.poe(mk,OSSOW,1.3-v*1.2,red(R,v),'#5d5a4c',.3)
    for x,y in((2.2,27.4),(5.2,29.6)): yy,xx=np.mgrid[0:32,0:32]+.5; f.poe(np.hypot(xx-x,yy-y)<1.95,OSSOW,.6,4,'#5d5a4c')
    c=np.concatenate([bez((7,23),(8,18),(9,13),(14,10.5)),bez((14,10.5),(18,8.5),(22,8),(28.5,6.5))]); mk,s,v,R=tubo(c,lambda s:np.interp(s,[0,.12,.45,.75,1],[3.4,4.8,5.6,6.3,6.2])); mk&=~((s>.9)&(abs(v-.05)<.13))
    f.poe(mk,ROSA,1.7-v*1.5,red(R,v),'#5e2229',.7); x,y=np.meshgrid(np.arange(32),np.arange(32)); n_=np.random.default_rng(11).random((16,16)).repeat(2,0).repeat(2,1)
    f.poe(mk&(n_>.74)&(s<.8),VERDE,1-v,red(R,v),'#2c3d17',.5); f.poe(mk&(s>.70)&(s<.77),VERDE,1-v,red(R,v),'#2c3d17',.6)
    f.poe(mk&(s>=.77),['#5a5552','#3b3735','#2a2725','#1b1918'],1.4-v*1.2,red(R,v)+1.5,'#0f0e0d',.35); f.poe(mk&(s>.8)&(abs(v-.05)<.13),['#0f0e0d'],0,red(R,v),'#0f0e0d')      # casco, com a fenda
    f.poe(mk&(s<.10),['#7a2a33','#9b3b42'],.5,red(R,v)+.5,'#3f141a',.6); return f.fim()
def cajado():
    """16x16: a cabeça do Wither de frente, igual à do bicho, na ponta do cajado de osso preto"""
    f=Fig(16); D=['#6a6a6a','#4b4b4b','#343434','#262626']
    for i in range(9): f.px(D[1 if i%3 else 0],(i,15-i),g=2); f.px(D[2 if i%4 else 1],(i+1,15-i),g=2); 
    for x,y in((0,14),(1,13),(2,12),(3,11),(4,10),(5,9)): f.px('#181818',(x,y),g=2)
    f.px('#8a8a8a',(3,12),(5,10),g=2); f.px('#555555',(5,8),(6,9),(7,10),(8,11),g=3); f.px('#7b7b7b',(6,8),(7,9),(8,10),g=3); f.px('#1d1d1d',(6,10),(7,11),g=3)
    q=TX['wither'][40:48,8:16].copy(); q[...,:3]=np.clip(q[...,:3]*1.22+8,0,255)
    f.a[1:9,7:15]=q; f.g[1:9,7:15]=8
    for i in range(8): f.a[0,7+i]=cor('#1c1c1c'); f.a[1+i,6]=cor('#1c1c1c'); f.a[1+i,15]=cor('#141414'); f.a[9,7+i]=cor('#141414'); f.g[0,7+i]=f.g[1+i,6]=f.g[1+i,15]=f.g[9,7+i]=6
    return f.fim()
def presa_h():
    """a presa curva do Hoglin aprovado: grossa, em gomos, saindo de um pedaço de couro dele, com brasa na raiz como nos cascos"""
    f=Fig(); c=np.concatenate([bez((3,28.5),(8,25),(10,23.5),(13,21.5)),bez((13,21.5),(23,17),(28.5,12.5),(25.5,1.2))]); mk,s,v,R=tubo(c,lambda s:np.interp(s,[0,.3,.42,.6,.8,.94,1],[2.5,2.8,5,4.7,3.4,1.6,.7])); f.poe(mk,MARFIM,1.5-v*1.6+((s*17).astype(int)%3==0)*.9,red(R,v),'#6b5b2c',.25)
    f.poe(mk&(s<.33),COURO,1.4-v+((s*42).astype(int)%2)*1.2,red(R,v),'#38190d'); f.poe(mk&(s<.05),MARFIM,2,red(R,v)+1,'#6b5b2c')
    PELE=['#e0a07a','#c67d60','#a9604a','#874838']; f.poe(mk&(s>.32)&(s<.47+.05*np.sin(v*9)),PELE,1.4-v*1.3,red(R,v)+1.6,'#54281d',.6)
    B_=['#fff0a0','#ffb63c','#f07a18','#c94a0c']; f.poe(mk&(s>.45+.05*np.sin(v*9))&(s<.505+.05*np.sin(v*9)),B_,1+abs(v)*1.6,red(R,v)+.6,'#7a2a08',.6,True); f.px('#6b5b2c',(23,13),(24,12),(24,11)); return f.fim()
def osso():
    """osso partido do Zoglin, com um resto de carne e o fogo azul que não apaga"""
    f=Fig(); y,x=np.mgrid[0:32,0:32]+.5
    c=bez((12,20),(18,14),(22,9),(24,0)); mk,s,v,R=tubo(c,lambda s:np.interp(s,[0,.3,.6,.85,1],[3,6.8,6.2,3.2,.6])+.9*np.sin(s*21)); f.poe(mk,ALMA,1.2+abs(v)*2.3-s*.2,1.5,'#0d6d80',.35,True)
    c2=bez((14,18),(9,13),(10,9),(12.5,4)); mk,s,v,R=tubo(c2,lambda s:np.interp(s,[0,.4,1],[3.4,3,.5])); f.poe(mk,ALMA,1.4+abs(v)*2,1.5,'#0d6d80',.3,True)
    c=bez((5,27),(12,20),(17,15),(23.5,8.5)); mk,s,v,R=tubo(c,lambda s:np.interp(s,[0,.5,1],[2.5,2.4,3.6])); dente=(x-23.5)-(y-8.5)+np.where((v*3).astype(int)%2==0,2.2,-1.2); mk&=(s<.90+.1*np.where(((v+1)*2.5).astype(int)%2==0,1,0)); f.poe(mk,OSSOW,1.1-v*1.4,red(R,v)+.5,'#4f5a58',.35)
    for X,Y in((3.6,24.4),(7.2,28.2)): f.poe(np.hypot(x-X,y-Y)<3,OSSOW,np.clip(1+(x-X)*.35+(y-Y)*.3,0,3),5,'#4f5a58',.2)
    mk,s,v,R=tubo(c,lambda s:3.3+0*s); f.poe(mk&(s>.34)&(s<.56+.05*np.sin(v*7)),['#ff9c98','#e87078','#c14f5c','#8f3a44'],1.4-v*1.3,red(R,v)+1,'#541f28',.6); f.poe(mk&(s>.5+.04*np.sin(v*7))&(s<.585+.05*np.sin(v*7)),['#7f9d48','#5f7f33','#476127'],1-v,red(R,v)+1,'#2c3d17',.5)
    f.px('#4f5a58',(17,14),(18,14),(18,13),(19,13)); f.px('#2fd6db',(20,12),(21,11),luz=True); return f.fim()
def roda(q=0,n=6):
    """a roda das costas do Blaze: anel de tijolo do Nether e varas, uma sim outra não com chama. q: quadro da animação"""
    f=Fig(); y,x=np.mgrid[0:32,0:32]+.5; X,Y=x-16,y-16; r=np.hypot(X,Y); VARA=['#ffffa8','#ffe04a','#ffb21e','#d9780a','#8e3e05']; FG=['#fff7b0','#ffd83d','#f79a12','#d9600a']; g0=q/n*90
    for i in range(8):
        a=np.radians(i*45+g0); u=X*np.sin(a)-Y*np.cos(a); w=X*np.cos(a)+Y*np.sin(a); lon=i%2==0; fim=13 if lon else 12.2
        if lon: fl=(u>10.6)&(u<15.9)&(abs(w)<np.interp(u,[10.6,12.4,15.9],[2,2.7,.35])); f.poe(fl,FG,1.1+(u-12)*.55+abs(w)*.5,2,'#c24a06',.4,True)
        f.poe((u>6.5)&(u<fim-(1.4 if lon else 0))&(abs(w)<1.35),VARA,np.clip((12-u)*.75,0,4),2.6,'#a34f08',.3,True)
    f.poe((r>4.7)&(r<7.9),['#5a3038','#40212a','#2c161c'],1+(np.degrees(np.arctan2(X,-Y))//22.5%2)*.8-(r<6)*.4,4,'#180a0f',.3); f.poe((abs(X+Y)<1.7)&(r<5.2),VARA,2-(X-Y)*.25,2.6,'#8e3e05',.3,True); return f.fim()
def ascii_(t,pal,luz='',g=1.0):
    f=Fig(16)
    for y,l in enumerate(t.strip('\n').split('\n')):
        for x,c in enumerate(l):
            if c!='.' and c in pal: f.px(pal[c],(x,y),g=g,luz=c in luz)
    return f.a,np.maximum(f.g,1),f.lum
PS={'k':'#2e1014','r':'#a13d3d','R':'#bd5148','d':'#7c2c30','D':'#5c1f25','g':'#5a5458','G':'#403b40','h':'#f3e6d6','H':'#c9a99a','t':'#1f9a8c','T':'#13706c','b':'#0c4446','y':'#ffd76a','o':'#f58a1f','O':'#c9480d','m':'#4a1a14'}
COURO_S="""
..h..........h..
.kk.h.kkkk.h.kk.
kGgkkkRRRRkkkgGk
kGgrRRRrRrRRrgGk
.kdrRrRRRRrRrdk.
h.kdRRrtTrRRdk.h
.hkdRrTttTtRdkh.
..kdrRtTttrrdk..
h.kdRrRtTrRrdk.h
.hkdrRRrRrrRdkh.
.kdrRrrRRrrRrdk.
kGgdrdkkkkdrdgGk
kGGgkk....kkgGGk
kOoGk......kGoOk
.kkk........kkk.
"""
BOTAS_S="""
................
..tbt......tbt..
.tTttk...ktTttb.
.kRrdk...kRrrdk.
hkRrdk...kRrrdkh
.kRrdk...kRrrdk.
hkrrdk...kRrddkh
.kRrDk...kRrrDk.
.krgDkk..kkrggDk
kGgggGgk.kGgggGk
kgggGgGgkgggGgGk
kGgGgGGGkGgGgGGk
kOoyoOoOkOoyoOok
.kOOkOOk.kOOkOk.
"""
def couro(): return ascii_(COURO_S,PS,'yo')
def botas(): return ascii_(BOTAS_S,PS,'yoO',2)
def nucleo(q=0):
    """pedacinho do Cubo de Magma Mutante: três cascas escuras com lava viva no meio, e os olhos dele. q: 0 a 3, a lava pulsa e as cascas respiram"""
    f=Fig(16); C=['#6a1d12','#4a120c','#34090a','#220506']; L_=[['#fff3a0','#ffc640','#f58a1f','#d9560d'],['#ffe27a','#ffad2c','#ee7514','#c9480d'],['#ffc640','#f58a1f','#d9560d','#b03a08'],['#ffe27a','#ffad2c','#ee7514','#c9480d']][q]; ab=(0,1,1,0)[q]; rg=np.random.default_rng(3)
    def cx(x,y,w,h,pal,luz=False,topo=True):
        for j in range(h):
            for i in range(w):
                b=i in(0,w-1) or j==h-1; k=3 if b and not luz else int(np.clip(1+(j==0 and topo)*-1+rg.integers(0,2),0,2)); f.px(pal[k] if not luz else pal[int(np.clip(abs(i-w/2+.5)/w*5+rg.integers(0,2)-.3,0,3))],(x+i,y+j),g=6 if luz else 8,luz=luz)
    cx(4,4,8,9,L_,True); cx(2,2-ab+1,12,5,C); cx(1,8,14,3,C); cx(3,12+ab-(1 if ab else 0),10,2,C)
    y=4-ab
    for x in(4,9): f.px('#e8641a',(x,y),(x+1,y),(x+2,y),luz=True); f.px('#fdee72',(x,y+1),(x+1,y+1),(x+2,y+1),luz=True)
    f.px(L_[1],(6,9),(7,8),(7,9),luz=True); f.px(L_[2],(8,9),(8,10),(11,8),luz=True)
    return f.a,np.maximum(f.g,1),f.lum
ITENS=dict(tentaculo=tentaculo,bracao=bracao,cajado=cajado,presa=presa_h,osso=osso,roda=roda,couro=couro,botas=botas,nucleo=nucleo)
# ================================================================ 3D e prancha
CABO=dict(tentaculo=(7,24),bracao=(4,26),presa=(6,26),osso=(9,23),roda=(16,16)); NOMES=dict(tentaculo='Tentáculo de Ghast',bracao='Bração Podre',cajado='Cajado do Esqueleto Wither',presa='Presa de Hoglin',osso='Osso Furioso',roda='Roda de Fogo',couro='Couro de Strider',botas='Botas de Strider',nucleo='Núcleo de Magma')
def voxel(fg,cabo,vira=False):
    """figura em 3D com o cabo na origem, ponta para cima e para a frente; vira: troca o lado da frente"""
    a,g,l=fg; n=len(a); c,r=cabo
    if vira: a,g,l=[np.asarray(q)[::-1,::-1].swapaxes(0,1) for q in(a,g,l)]; c,r=n-1-r,n-1-c
    G=np.pad(np.where(a[...,3]>100,g,0),1); o=[]; viz=dict(cima=(-1,0),baixo=(1,0),frente=(0,1),tras=(0,-1))
    for y in range(n):
        for x in range(n):
            if a[y,x,3]>100: o.append(dict(p=(-g[y,x]/2,y-r-.5,-(x-c+.5)),t=(g[y,x],1,1),fs={f:a[y:y+1,x:x+1] for f in FC if f not in viz or G[y+1+viz[f][0],x+1+viz[f][1]]<g[y,x]},luz=bool(l[y,x])))
    return o
def cajado3d():    # o mesmo cajado A aprovado (meio3.py)
    w,k='wither','wither_skeleton'; K_=lambda t,uv,x,y,z,ww,h,d,t0: dict(tx=t,uv=uv,t0=t0,p=(x,y,z),t=(ww,h,d),esp=False)
    return [K_(k,(0,16),-.8,-12,-.8,1.6,14,1.6,(2,12,2)),K_(k,(0,16),-.8,2,-.8,1.6,14,1.6,(2,12,2)),K_(w,(0,22),-1.3,-1.5,-1.3,2.6,4,2.6,(3,10,3)),K_(w,(0,16),-2.6,-13,-1.4,5.2,1.5,2.8,(20,3,3)),K_(w,(0,0),-2.3,-17.6,-2.3,4.6,4.6,4.6,(8,8,8))]
VIRA=dict(tentaculo=True,bracao=False,presa=False,osso=False,roda=False)
def namao(k):
    if k=='cajado': q=P('mao',(-1,9,0),(28,0,0),cajado3d()); q['s']=1.05; return q
    if k=='roda': q=P('mao',(-1,9.5,-3.4),(28,90,0),voxel(roda(),CABO[k])); q['s']=.62; return q
    q=P('mao',(-1,9,0),(dict(tentaculo=20,bracao=8,presa=26,osso=24)[k],0,0),voxel(ITENS[k](),CABO[k],VIRA[k])); q['s']=.72; return q
def jogador(item=None,bota=False):
    s='steve'; sR=mist(reg('strider',0,0,64,30),4,by=1,bx=2,ordem=False); rr=liso('#a13d3d','#bd5148','#8f3437','#a13d3d',sem=2); cz=liso('#5a5458','#403b40','#4c464a',sem=3); mg=liso('#ffd76a','#f58a1f','#c9480d','#f58a1f',sem=4); vd=liso('#1f9a8c','#13706c','#23a596',sem=5); pe=liso('#f3e6d6','#c9a99a',sem=6)
    def b(l): return [K(rr,4,4,4,0,5.6,0,inf=.5),K(vd,4,1,4,0,4.6,0,inf=.8),K(cz,4,2,5,0,9.4,-.5,inf=.62),K(mg,4,1,5,0,11.6,-.5,luz=True,inf=.64)]+[K(pe,2,1,1,l*3.2,6.2+i*1.7,z,inf=-.25) for i,z in enumerate((-1,1))] if bota else []
    return [P('c',(0,0,0),(0,0,0),[B(s,(0,0),-4,-8,-4,8,8,8),B(s,(16,16),-4,0,-2,8,12,4)],[P('bd',(-5,2,0),(-28,0,3) if item else (8,0,3),[B(s,(40,16),-3,-2,-2,4,12,4)],[item] if item else []),P('be',(5,2,0),(8,0,-3),[B(s,(32,48),-1,-2,-2,4,12,4)])]),P('pd',(-2.5 if bota else -1.9,12,0),(3 if bota else 6,0,0),[B(s,(0,16),-2,0,-2,4,12,4)]+b(-1)),P('pe',(2.5 if bota else 1.9,12,0),(-9 if bota else -6,0,0),[B(s,(16,48),-2,0,-2,4,12,4)]+b(1))]
def origem():
    import modelos27 as M, nether5, ghast27
    return dict(tentaculo=ghast27.ghast_cubo('2',.1),bracao=M.zumbi(),presa=nether5.N['hoglin'],osso=nether5.N['zoglin'],roda=nether5.N['blaze'],couro=nether5.N['strider'],botas=nether5.N['strider'],nucleo=M.MAG['c'])
FRASE=dict(tentaculo='gomos brancos e ponta em gancho, para puxar',bracao='carne podre, casco preto e o osso virou cabo',cajado='o cajado A aprovado, com a cabeça do Wither',presa='presa curva, couro dele no cabo e brasa na raiz',osso='osso partido com o fogo azul que não apaga',roda='o anel escuro e as varas das costas',couro='pelos claros, pés de brasa e musgo azul',botas='sola de brasa, cano vermelho e barra de musgo',nucleo='cascas escuras, lava viva e os olhos dele')
COMP=dict(tentaculo='diamond_sword',bracao='diamond_sword',cajado='blaze_rod',presa='netherite_sword',osso='bone',roda='nether_star',couro='leather',botas='golden_boots',nucleo='magma_cream')
def prancha():
    import gerar27 as G; O_=origem(); m=14; Lm=(250,270); col=3; W=1990; cw=(W-m*4)//3; ch=640; im=Image.new('RGB',(W,210+3*(ch+m)),G.ESC); d=ImageDraw.Draw(im)
    G.texto(d,(m,12),'O que os mutantes do Nether soltam',32); G.texto(d,(m,60),'No tamanho normal do inventário, entre itens do Minecraft',20,(255,210,90)); d.rectangle((m,92,W-m-1,196),fill=(198,198,198)); x=m+14
    icones={k:f()[0] for k,f in ITENS.items()}
    import piglin27, machadoes27 as H
    for a in [TX['i_diamond_sword'],TX['golden_axe'],TX['i_bone']]+list(icones.values())+[TX['i_leather'],TX['i_magma_cream'],TX['i_golden_boots'],H.PARES['a'][0][0],piglin27.ESP['a'][0]]: G.casa(im,x,104,a,32); x+=40
    x+=30
    for a in icones.values(): G.casa(im,x,104,a,64); x+=76
    d=ImageDraw.Draw(im); G.texto(d,(m+14,150),'3 do jogo, os 9 novos, 3 do jogo, Meia-lua e Facão',16,(60,60,60),False)
    for i,k in enumerate(ITENS):
        X=m+(i%3)*(cw+m); Y=210+(i//3)*(ch+m); d=ImageDraw.Draw(im); d.rectangle((X,Y,X+cw-1,Y+ch-1),fill=(52,58,68)); G.texto(d,(X+12,Y+8),NOMES[k],25,(120,230,140)); G.texto(d,(X+12,Y+40),FRASE[k],17,(225,225,225),False); y=Y+72
        G.casa(im,X+22,y+10,icones[k],256); d=ImageDraw.Draw(im); 
        # do lado: comparação e bicho
        x2=X+300; G.casa(im,x2+10,y+10,TX['i_'+COMP[k]],96); d=ImageDraw.Draw(im); G.texto(d,(x2+4,y+114),'do jogo',15,(200,200,200),False); G.casa(im,x2+10,y+156,icones[k],96); d=ImageDraw.Draw(im); G.texto(d,(x2+4,y+260),'o nosso',15,(200,200,200),False)
        x3=x2+130; l=(X+cw-12-x3,266)
        if k=='cajado': q=Image.open(f'{AQUI}/../esqueleto-wither-mago.png').convert('RGB').crop((530,40,840,450)); q.thumbnail(l); b=Image.new('RGB',l,FUNDO); b.paste(q,((l[0]-q.width)//2,(l[1]-q.height)//2)); im.paste(b,(x3,y+2))
        else: ps=O_[k]; im.paste(foto(ps,30,cabe(ps,l,(30,),m=16),l),(x3,y+2))
        y+=290; h=Y+ch-12-y; w=(cw-36)//2
        if k in CABO or k=='cajado':
            solo=[P('m',(0,0,0),(0,0,-20) if k=='cajado' else (0,0,0),cajado3d() if k=='cajado' else voxel(ITENS[k](),CABO[k],VIRA[k]))]; yw=20 if k=='cajado' else 60; im.paste(foto(solo,yw,cabe(solo,(w,h),(yw,),m=24),(w,h)),(X+12,y)); j=jogador(namao(k)); yw=dict(roda=25,cajado=30,presa=-45).get(k,-82); im.paste(foto(j,yw,cabe(j,(w,h),(yw,),m=16),(w,h)),(X+24+w,y))
        elif k in('botas','couro'):
            if k=='botas':
                j=jogador(bota=True); im.paste(foto(j,18,cabe(j,(w,h),(18,),m=16),(w,h)),(X+12,y)); im.paste(foto(j,28,15,(w,h),centro=(0,18.5),pitch=18),(X+24+w,y))
            else: a=icones['couro']; t=np.zeros((h,2*w+12,3),np.uint8)+np.array(FUNDO,np.uint8); b=Image.fromarray(t); s=[P('m',(0,0,0),(0,0,0),voxel(couro(),(8,8)))]; b.paste(foto(s,70,11,(w,h)),(0,0)); s=[P('m',(0,0,0),(0,0,0),voxel(botas(),(8,8)))]; b.paste(foto(s,70,11,(w,h)),(w+12,0)); im.paste(b,(X+12,y)); G.texto(ImageDraw.Draw(im),(X+22,y+6),'no chão: o couro e as botas que ele vira',15)
        else:
            d=ImageDraw.Draw(im); G.texto(d,(X+12,y),'Animação: a lava pulsa e as cascas respiram',15,(200,200,200),False)
            for q in range(4): G.casa(im,X+22+q*152,y+34,nucleo(q)[0],128)
    im.save(f'{AQUI}/itens-nether.png')
    os.makedirs(f'{AQUI}/itens-nether',exist_ok=True); sv=lambda a,n: Image.fromarray(a.astype(np.uint8)).save(f'{AQUI}/itens-nether/{n}.png')
    for k,a in icones.items(): sv(a,k)
    sv(np.concatenate([roda(q)[0] for q in range(6)]),'roda-animada'); sv(np.concatenate([nucleo(q)[0] for q in range(4)]),'nucleo-animado')
    fs=[]
    for t in range(24):
        b=Image.new('RGB',(620,310),(198,198,198)); G.casa(b,25,27,roda(t%6)[0],256); G.casa(b,337,27,nucleo(t//3%4)[0],256); fs.append(b)
    fs[0].save(f'{AQUI}/itens-nether-animados.gif',save_all=True,append_images=fs[1:],duration=90,loop=0)
if __name__=='__main__': prancha()
