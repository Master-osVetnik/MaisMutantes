#!/usr/bin/env python3
"""Ícones de 32x32 dos 5 arcos do Esqueleto Mutante, em duas direções (A clássica, B com empunhadura de osso).
Tudo é desenhado aqui por conta; nenhum pixel do Minecraft é lido. Uso: python icones_arcos.py (precisa de numpy e pillow).
Gera A/ e B/: arco_<material>.png, _pulling_0, _1 e _2, e a camada opcional *_brilho.png (só nos três que têm luz).
Eixos do arco: s corre de ponta a ponta (+ em cima à direita), f aponta para onde a flecha vai (em cima à esquerda)."""
import os
import numpy as np
from PIL import Image
AQUI=os.path.dirname(os.path.abspath(__file__)); N=32; Q=2**.5
YY,XX=np.mgrid[0:N,0:N]+.5; S_=((XX-16)-(YY-16))/Q; F_=(-(XX-16)-(YY-16))/Q      # cada pixel nos eixos do arco
PUXA=(0,.45,.75,1.); NO=(None,-4.6,-7.2,-9.8); FL=26.                          # quanto dobra, onde fica o fim da flecha, comprimento dela
ARCOS=('madeira_raiz','cobre_oxidado','ardosia_redstone','ametista','sculk'); QUADROS=('','_pulling_0','_pulling_1','_pulling_2')
h=lambda c:tuple(int(c[i:i+2],16) for i in(1,3,5))
def uni(v): v=np.asarray(v,float); return v/max(1e-9,np.hypot(*v))
class Tela:
    def __init__(s): s.c=np.zeros((N,N,3),np.uint8); s.m=np.zeros((N,N),bool); s.g=np.zeros((N,N),bool)
    def poe(s,mk,pal,idx=0,borda=None,luz=(),por_cima=False):
        """mk pintada com pal[idx]; borda: contorno de 1 pixel (por_cima: também sobre o que já existe); luz: índices que brilham"""
        mk=mk.copy(); mk[0]=mk[-1]=False; mk[:,0]=mk[:,-1]=False                 # a beirada da imagem fica só para o contorno
        if borda:
            v=np.zeros_like(mk); v[1:]|=mk[:-1]; v[:-1]|=mk[1:]; v[:,1:]|=mk[:,:-1]; v[:,:-1]|=mk[:,1:]; v&=~mk
            if not por_cima: v&=~s.m
            s.c[v]=h(borda); s.m|=v; s.g&=~v
        i=np.clip(np.round(np.broadcast_to(idx,mk.shape)),0,len(pal)-1).astype(int); s.c[mk]=np.array([h(p) for p in pal],np.uint8)[i][mk]; s.m|=mk
        s.g=np.where(mk,np.isin(i,luz),s.g)
    def img(s,so_luz=False): return Image.fromarray(np.dstack([s.c*(s.g if so_luz else s.m)[...,None],(s.g if so_luz else s.m)*255]).astype(np.uint8),'RGBA')
def tubo(p,q=None):
    """pixel mais perto da linha p: t de 0 a 1, comprimento andado e distância com sinal (+ = lado de fora do arco)"""
    p=np.array(p,float); d=np.diff(p,axis=0); L=np.hypot(*d.T); ac=np.concatenate([[0],np.cumsum(L)]); me=np.full((N,N),1e9); T=np.zeros((N,N)); V=np.zeros((N,N))
    for a,v,l,c in zip(p,d,L,ac):
        if l<1e-6: continue
        k=np.clip(((S_-a[0])*v[0]+(F_-a[1])*v[1])/l**2,0,1); ds,df=S_-a[0]-k*v[0],F_-a[1]-k*v[1]; r=np.hypot(ds,df); m=r<me; lado=np.sign(v[0]*df-v[1]*ds); me=np.where(m,r,me); T=np.where(m,c+k*l,T); V=np.where(m,np.where(lado==0,1,lado)*r,V)
    return me,T/ac[-1],T,V
def linha(a,b):
    """linha de 1 pixel, sem degrau duplo"""
    mk=np.zeros((N,N),bool); p=lambda q:(16+(q[0]-q[1])/Q,16+(-q[0]-q[1])/Q); (x0,y0),(x1,y1)=p(a),p(b); n=int(max(abs(x1-x0),abs(y1-y0)))+1; o=[]
    for i in range(n+1):
        x,y=int(x0+(x1-x0)*i/n),int(y0+(y1-y0)*i/n)
        if 0<=x<N and 0<=y<N: mk[y,x]=True; o.append((x,y))
    return mk,o
def poli(ps):
    """polígono nos eixos do arco"""
    ps=np.array(ps,float); d=np.zeros((N,N),bool)
    for a,b in zip(ps,np.roll(ps,-1,0)):
        c=(a[1]>F_)!=(b[1]>F_)
        with np.errstate(all='ignore'): d^=c&(S_<(b[0]-a[0])*(F_-a[1])/(b[1]-a[1])+a[0])
    return d
class Forma:
    """linha do meio do arco. pts: metade de cima (s,f), do punho à ponta; baixo: quanto a metade de baixo encolhe"""
    def __init__(o,pts,k,reto=False,baixo=1.,torto=None):
        o.r={}
        for l in(1,-1):
            p=np.array(pts,float)
            if not reto:                                                        # arredonda
                for _ in range(3): p=np.concatenate([p[:1],np.repeat(p[:-1],2,0)*np.tile([[.75],[.25]],(len(p)-1,1))+np.repeat(p[1:],2,0)*np.tile([[.25],[.75]],(len(p)-1,1)),p[-1:]])
            t=p[:,0]/p[-1,0]
            if torto: p[:,1]+=np.array([torto(l,x) for x in t])
            if l<0: g=p[0].copy(); p=(p-g)*baixo+g
            p[:,0]-=2.2*k*t**2; p[:,1]-=3.4*k*t**2; p[:,0]*=l; o.r[l]=p
        o.todo=np.concatenate([o.r[-1][::-1],o.r[1][1:]])
    def em(o,l,t):
        """ponto, direção para a ponta e direção para fora"""
        p=o.r[l]; d=np.diff(p,axis=0); L=np.hypot(*d.T); ac=np.concatenate([[0],np.cumsum(L)]); x=t*ac[-1]; i=min(len(L)-1,max(0,int(np.searchsorted(ac,x,'right'))-1)); u=d[i]/L[i]; n=np.array([-u[1],u[0]])*l; return p[i]+u*(x-ac[i]),u,n
def lasca(T,b,d,c,w,pal,borda,luz=()):
    """cristal: triângulo comprido, metade clara e metade escura"""
    d=uni(d); n=np.array([-d[1],d[0]]); b=np.array(b); mk=poli([b-n*w,b+d*c*.55-n*w*.8,b+d*c,b+d*c*.55+n*w*.8,b+n*w]); v=(S_-b[0])*n[0]+(F_-b[1])*n[1]; e=((S_-b[0])*d[0]+(F_-b[1])*d[1]); cl=-n[0]*.2+n[1]>0
    T.poe(mk,pal,np.where(e>c*.72,0,np.where((v>0)==cl,1,2)),borda,luz)
def osso(T,F):
    """empunhadura: osso do antebraço do mutante, à vista entre as duas metades; as pontas entram no material"""
    p,_,_=F.em(1,0); O=('#fffef6','#e6e3d6','#bdb9aa','#8f8b7d'); a,b=np.array([-6.2,p[1]-.1]),np.array([6.2,p[1]-.1]); me,t,u,v=tubo([a,b]); mk=(me<1.5)
    for q in(a,b):
        for o in(1.3,-1.3): mk|=np.hypot(S_-q[0],F_-q[1]-o)<1.55
    T.poe(mk,O,1.3-v*.8,'#3b382f',por_cima=True)
def corda(T,F,k,pal,luz=(),t=.9,dentro=1.,listra=0):
    a,b=(F.em(l,t)[0]-F.em(l,t)[2]*dentro for l in(1,-1)); no=np.array([0,(NO if T.base is None else NO_B)[k]]) if k else None
    for p,q in(((a,no),(b,no)) if k else ((a,b),)):
        mk,o=linha(p,q); ix=np.zeros((N,N))
        if listra:
            for i,(x,y) in enumerate(o): ix[y,x]=(i//listra)%2
        T.poe(mk,pal,ix,None,luz)
    return a,b
def flecha(T,k,haste,borda,cabeca,cores,luz=''):
    """haste de 2 pixels com contorno, por cima do arco; a cabeça é um desenho pronto, com a ponta no canto de cima à esquerda"""
    if not k: return
    if T.base is not None: return flecha_b(T,k,haste,borda,cores,luz)
    a=NO[k]; o=2*(k-1); T.poe((S_>-.3)&(S_<1.)&(F_>a-.4)&(F_<16-1.4*o),haste,np.where(S_>.3,1,0),borda,por_cima=True)
    for y,l in enumerate(cabeca.split()):
        for x,q in enumerate(l):
            if q!='.': T.c[y+o,x+o]=h(borda if q=='k' else cores[q]); T.m[y+o,x+o]=True; T.g[y+o,x+o]=q in luz
NO_B=(None,-7.,-8.4,-9.8)                                                    # a flecha da B anda 1 pixel por quadro, inteira
CAB_B=dict(madeira_raiz="""
kkk....
kWWk...
kWWwkk.
.kwwwdk
..kwdRk
..kdRrk
...kkk.""",cobre_oxidado="""
kkkkkk.
kLLLggk
kLgggk.
kLgGGk.
kggGOk.
kgkkko.
.k.....""",ardosia_redstone="""
kkkk...
kAkkk..
kkYORk.
kkORRDk
.kRRDDk
..kDDk.
...kk..""",ametista="""
kkkk...
kWWLkk.
kWWLLmk
kLLmmk.
.kLmDk.
.kmkkk.
..k....""",sculk="""
..kkkkk.
.kWCCCCk
kWkkkkk.
kCkWCCk.
kCkCkkk.
kCkCkW..
kCkkk...
.k......""")
def flecha_b(T,k,haste,borda,cores,luz):
    """na B a flecha corre ao lado do punho, por trás dele: o osso fica inteiro e com os mesmos pixels do arco parado"""
    b=T.base; z=(np.abs(S_)<5.6)&(F_>4.9); T.c[z]=b.c[z]; T.m[z]=b.m[z]; T.g[z]=b.g[z]        # punho igual ao do arco parado
    fr=T.m&(np.abs(S_)<7)&(F_>4.6); c,m,g=T.c.copy(),T.m.copy(),T.g.copy(); o=k-1
    T.poe((S_>-.3)&(S_<1.)&(F_>NO_B[k]-.4)&(F_<16.6-1.4*o),haste,np.where(S_>.3,1,0),borda,por_cima=True)
    d=fr.copy(); d[1:]|=fr[:-1]; d[:-1]|=fr[1:]; d[:,1:]|=fr[:,:-1]; d[:,:-1]|=fr[:,1:]; d&=(np.abs(S_)<1.3)&~fr; T.c[d]=T.c[d]*.45      # sombra de contato
    for y,l in enumerate(CAB_B[T.n].split()):
        for x,q in enumerate(l):
            if q!='.': T.c[y+o,x+o]=h(borda if q=='k' else cores[q]); T.m[y+o,x+o]=True; T.g[y+o,x+o]=q in luz
    T.c[fr]=c[fr]; T.m[fr]=m[fr]; T.g[fr]=g[fr]
# ------------------------------------------------------------------------------------------------ os cinco
def madeira_raiz(T,k,B):
    M=('#b98a55','#94683a','#734b29','#543319','#3a2110'); C='#1f1109'; R=('#c99a63','#a3743f','#7d5430')
    F=Forma([(0,8),(6,7.9),(10.4,5),(12.4,1.6),(13.2,-1.8)],PUXA[k],baixo=.93 if B else 1,torto=lambda l,x:(.75 if B else .55)*np.sin(x*8.5+(0 if l>0 else 2.4))*np.sin(x*np.pi))
    corda(T,F,k,('#f2f1ea','#cfd0c8'),t=.88,listra=3)
    if not B or k<3:                                                               # fiapos de teia perto das pontas
        for l in(1,-1): p,u,n=F.em(l,.70); T.poe(linha(p-n*1.5,p-n*(3.6 if k else 4.4)+u*.6)[0]&~T.m,('#dfe0d8',),0)
    for l in(1,-1):                                                                # galhos da ponta e raiz fina pendurada
        p,u,n=F.em(l,.95); q,u2,n2=F.em(l,.52 if l>0 else .44)
        for a,b,r in((p,p+u*(3.4-.3*k)-n*1.2,.85),(p-u,p+n*3.4+u*2.6,.8)): me,*_=tubo([a,b]); T.poe(me<r,R,1.4 if l>0 else 1.8,C)
        me,*_=tubo([q,q+n2*2.9-u2*(1.2 if l>0 else -1),q+n2*3.9+u2*(1. if l>0 else 2.4)]); T.poe(me<.62,R,1.6,C)
    me,t,u,v=tubo(F.todo); w=np.abs(t-.5)*2; r=(2.5 if B else 1.95)-.55*w+.42*np.sin(t*31+.6)*(1.3 if B else 1); mk=me<r; veio=np.sin(u*1.25+v*1.1+2*np.sin(u*.33)); i=2-v/r*1.25+np.where(veio>.72,1.2,0)-np.where(veio<-.82,.8,0)
    T.poe(mk,M,i,C)
    for x0,l in((.20,1),(.34,1),(.52,1),(.20,-1),(.34,-1),(.52,-1)):               # raiz clara enrolada, em faixas tortas
        if B and x0<.3: continue
        p,u_,n=F.em(l,x0); me2,_,_,v2=tubo([p-n*3.4-u_*1.3,p+n*3.4+u_*1.3]); f=mk&(me2<.85); T.poe(f,R,np.where(v*1.>.4,0,1)+(v<-1),None); f2=mk&~f&(np.roll(np.roll(f,1,0),1,1)); T.poe(f2,M,4)
    if B:
        osso(T,F)
        for l in(1,-1): p,u_,n=F.em(l,.30); me,*_=tubo([p-n*1.6,p+n*1.2-u_*2.2]); T.poe(me<.7,R,1,C,por_cima=False)
    flecha(T,k,('#b98a55','#734b29'),C,"""
kkk......
kWWkk....
kWWWkk...
.kWWwwk..
.kkWwwdk.
..kwwRRrk
...kdRrRk
....krRkk
.....kk..""",dict(W='#fffef6',w='#e6e3d6',d='#bdb9aa',R='#c99a63',r='#7d5430'))
def cobre_oxidado(T,k,B):
    CO=('#ffc196','#ee9468','#cf7047','#a34f30','#6f311d'); VE=('#a8ecc9','#74cba6','#4ea687','#337a66','#1f5548')
    F=Forma([(0,7.6),(6,7.9),(10.8,5.4),(13,2),(14,-1.4)],PUXA[k],baixo=.93 if B else 1)
    corda(T,F,k,('#f0a06f','#9a4a2c'),t=.86,listra=2)
    for l in(1,-1):                                                                # ponta que enrola para fora
        p,u,n=F.em(l,.9); me,_,x,v=tubo([p,p+u*2.2,p+u*3.2+n*1.6,p+u*3+n*4.2,p+u*1.2+n*5.8]); T.poe(me<(1.05 if B else .9),VE,1.4-(x>5),'#12352d')
    me,t,u,v=tubo(F.todo); w=np.abs(t-.5)*2; n=5 if B else 5; g=(w*n)%1; pl=np.floor(w*n); sob=np.where(w*n>.0,g,0)
    r=(2.6 if B else 1.95)-.6*w+np.where(v>0,(2.0 if B else 1.9)*(g-.3),.15); mk=(me<r)
    ver=(pl>=1)&(v>-.75); man=np.sin(u*2.1+pl*2.)+np.sin(v*2.3+u*.9); ver=np.where(pl==1,man>-.3,ver)&(v>-.75)|((pl==0)&(man>1.35)); ver&=~((pl>1)&(man>1.55))
    i=2-v/np.maximum(r,.8)*1.2+np.where(g<.16,1.9,0)*(pl>0)-np.where(g>.8,.9,0); T.poe(mk&ver,VE,i,'#12352d'); T.poe(mk&~ver,CO,i,'#2b1a14')
    if B:
        osso(T,F)
        for l in(1,-1): p,u_,nn=F.em(l,.27); me2,_,_,v2=tubo([p-nn*2.5,p+nn*3.2]); T.poe(me2<.95,CO,np.where(v>1,0,np.where(v>-1,1,3)),'#2b1a14',por_cima=False)
    flecha(T,k,('#ee9468','#a34f30'),'#2b1a14',"""
kkkk......
kLLLkkkk..
kLgggggLk.
kLgggGGGk.
.kggGGDkk.
.kggGOok..
.kgGDokk..
.kLGk.....
..kkk.....""",dict(L='#a8ecc9',g='#74cba6',G='#4ea687',D='#337a66',O='#ffc196',o='#cf7047'))
def ardosia_redstone(T,k,B):
    A=('#a3a3ad','#7d7d88','#5e5e68','#45454e','#303037'); C='#141418'; V=('#ffab8f','#ff4a34','#e01c14','#a80f10')
    F=Forma([(0,8),(6,7.9),(11.2,4.6),(14,.6),(14.8,-2.6)],PUXA[k],baixo=.94 if B else 1)
    corda(T,F,k,('#ff4a34','#e01c14'),(0,1),t=.88,listra=3)
    me,t,u,v=tubo(F.todo); T.poe((me<1.25)&(np.abs(t-.5)<.46),V,np.where(me<.6,1,2)-(k==3)*(me<.5),None,(0,1,2,3))      # miolo aceso
    g=1.2 if B else 1.
    pd=[(1,.345,6.4,3.8,9),(1,.65,5.6,3.6,-12),(1,.93,3.8,3.4,10),(-1,.345,6.0,3.8,-12),(-1,.65,5.9,3.6,10),(-1,.93,3.8,3.4,-12)]     # lado, lugar, largura, altura, giro
    if B: pd=[(1,.42,5.6,4.8,14),(1,.76,5.0,4.2,-17),(1,1.03,3.2,3.2,14),(-1,.42,5.2,4.6,-16),(-1,.76,4.8,4.0,15),(-1,1.03,3.0,3.,-14)]
    else: pd.append((1,0,6.,4.4,4))
    for j,(l,x,la,al,ang) in enumerate(pd):
        p,u_,n=F.em(l,min(x,1)); la*=g; a=np.radians(ang*(1.5 if B else 1)); d=np.cos(a)*u_+np.sin(a)*n; e=np.cos(a)*n-np.sin(a)*u_; p=p+n*((.4,-.3)[j%2]*g); X=(S_-p[0])*d[0]+(F_-p[1])*d[1]; Y=(S_-p[0])*e[0]+(F_-p[1])*e[1]
        mk=(np.abs(X)<al/2)&(np.abs(Y)<la/2)&(np.abs(X)/al+np.abs(Y)/la<.93); b=Y/la*2; q=np.floor(X*.9+7+j)%3
        T.poe(mk,A,2.2-b*1.3+(q==0)*.7-(q==2)*.3,C)
        if la>5.8:                                                                   # minério vermelho em cruz
            c=p+d*(.4 if j%2 else -.5)+e*(-.4 if j%3 else .5); r=np.abs((XX-16)-(c[0]-c[1])/Q)+np.abs((YY-16)-(-c[0]-c[1])/Q); T.poe(mk&(r<1.15),V,np.where(r<.62,1,2)-(k==3),None,(0,1,2))
    if B: osso(T,F)
    flecha(T,k,('#8f8f9a','#5e5e68'),C,"""
kkkk.....
kAAakk...
kAaRRRkk.
kaRYORRk.
.kROORDk.
.kRRRDDak
..kRDDaak
..kkkaak.
.....kk..""",dict(A='#a3a3ad',a='#5e5e68',Y='#ffd9c8',O='#ff8a70',R='#ff4a34',D='#c01810'),'YORD')
def ametista(T,k,B):
    P=('#fff0ff','#e3b4fb','#b97cea','#8a50cf','#5b2d9c','#3d1b70'); C='#26104a'
    F=Forma([(0,7.6),(4.4,7.7),(10.6,4.),(14.2,-2.4)],PUXA[k],reto=True,baixo=.94 if B else 1)
    corda(T,F,k,('#eeb2ff','#fbe2ff'),(0,1),t=.9,listra=4)
    for l in(1,-1):
        L=((.42,.35,6.6,1.6),(.74,.75,5.6,1.4)) if B else ((.13,.25,3.,1.),(.38,.4,5.4,1.35),(.70,.6,5.,1.25))
        for j,(x,inc,c,w) in enumerate(L):
            if B and l<0: c*=(.8,1.05)[j]
            p,u,n=F.em(l,x); lasca(T,p+n*.6,n+u*inc,c+.8,w,P[0:3],C,(0,))
    # três prismas retos por lado, cada um com uma face clara e uma escura
    nos=[F.em(l,x)[0] for l,x in((-1,.84),(-1,.60),(-1,.25),(1,.25),(1,.60),(1,.84))]; W=(1.5,1.95,2.3,1.95,1.5) if not B else (1.7,2.4,2.4,2.5,1.8); tom=(1.6,2.4,3.4,2.4,1.6)
    for j in((0,4,1,3) if B else (0,4,1,3,2)):
        a,b=nos[j],nos[j+1]; me,t,u,v=tubo([a-uni(b-a)*.8,b+uni(b-a)*.8]); mk=me<W[j]; i=tom[j]+np.where(v>W[j]*.35,-1,np.where(v>-W[j]*.35,0,1.1)); fio=(np.abs(u-t*0-(2.6 if j%2 else 4.2)+v*.7)<.45)&(v>0); T.poe(mk,P,np.where(fio,0,i),C,(0,))
    for l in(1,-1):                                                                # ponta em bico: a lasca maior de todas
        p,u,n=F.em(l,.80); lasca(T,p,u-n*.05,7.4-.9*(k>1),1.9 if B else 1.6,P[0:3],C,(0,))
    if B:
        osso(T,F)
        for l,c in((1,3.),(-1,2.4)): p,u,n=F.em(l,.27); lasca(T,p+u*1.2-n*1.,-u*1.+n*.45,c+1.2,1.,P[1:4],C)
    flecha(T,k,('#b97cea','#5b2d9c'),C,"""
kkk.......
kWWkkk....
kWWLLLkkk.
.kLWLLmkLk
.kLLWmmDkk
.kLLmWDDk.
..kmmDDDk.
..kkDDDkk.
..kLkkk...
...kk.....""",dict(W='#fff0ff',L='#e3b4fb',m='#b97cea',D='#7a42c2'),'W')
def sculk(T,k,B):
    D=('#2a8a99','#17596a','#0e3e4d','#0a2b38','#061c26'); C='#030d13'; L=('#d8ffff','#5cf4f6','#22b9c9')
    F=Forma([(0,7.8),(6,7.9),(10.6,4.8),(12.6,1.2),(13.2,-1.8)],PUXA[k],baixo=.94 if B else 1)
    corda(T,F,k,('#5cf4f6','#d8ffff'),(0,1),t=.86,listra=4)
    for l in(1,-1):                                                                # antenas em forquilha, como as do Warden
        p,u,n=F.em(l,.9)
        for a,r,cc in(((p,p+u*3.2-n*.6,p+u*(4.8-.35*k)+n*.6),.95,3.),((p,p+n*3.2+u*.8,p+n*4.6+u*2.6),.9,3.)): me,t,x,v=tubo(a); T.poe(me<r,(D[1],)+L[::-1],np.where(t>.88,3,np.where(t>.6,2,np.where(t>.45,1,0))),C,(1,2,3))
        for x,c in(((.34,3.8),(.6,3.6)) if B else ((.42,3.7),)): p,u,n=F.em(l,x+(.06 if l<0 else 0)); me,t,_,_=tubo([p,p+n*(c+.6)+u*.7]); T.poe(me<.6,(D[2],)+L[1:2],t>.62,C,(1,))
    me,t,u,v=tubo(F.todo); mk=me<(2.1 if B else 1.75)-.5*np.abs(t-.5)*2; car=[(1,.10,2.5,.3),(1,.36,2.5,.5),(1,.60,2.2,-.2),(1,.82,1.8,.3),(-1,.20,2.6,-.1),(-1,.46,2.35,.6),(-1,.72,2.1,.1)]
    som=np.zeros((N,N))+2.6-v*.45
    for l,x,r,o in car:                                                            # caroços
        if B: r*=1.18
        p,_,n=F.em(l,x); c=p+n*o; q=np.hypot(S_-c[0],F_-c[1]); a=q<r; som=np.where(a,2.2-(F_-c[1])/r*1.5,som); mk|=a
    T.poe(mk,D,som,C)
    for j,(l,x,o) in enumerate(((1,.06,.6),(1,.27,-.7),(1,.40,.9),(1,.58,-.6),(1,.72,.6),(1,.90,-.2),(-1,.16,-.9),(-1,.26,.9),(-1,.44,-.4),(-1,.58,.9),(-1,.74,-.3),(-1,.92,.2))):   # pontos de luz
        if B and x<.3: continue
        p,u_,n=F.em(l,x); q=p+n*o; X,Y=16+(q[0]-q[1])/Q,16+(-q[0]-q[1])/Q; a=(np.abs(XX-X)<=(1.0 if j%3==0 else .5))&(np.abs(YY-Y)<=.5); T.poe(a&mk,L,np.where(XX<X,1,2)-(k==3),None,(0,1,2))
    if B:
        osso(T,F)
        for l in(1,-1): p,u_,n=F.em(l,.29); me,*_=tubo([p-n*1.8,p+n*.2-u_*2.4]); T.poe(me<.8,D,1,C)
    flecha(T,k,('#5cf4f6','#17596a'),C,"""
..kkkkkk..
.kWWCCCck.
kWCkkkkkk.
kWkkkkkk..
kCkkWCCck.
kCkkCkkkk.
kCkkCkWk..
kckkckkCck
.kk.kk.kck""",dict(W='#d8ffff',C='#5cf4f6',c='#22b9c9'),'WCc')
FUNC=dict(zip(ARCOS,(madeira_raiz,cobre_oxidado,ardosia_redstone,ametista,sculk))); LUZ=ARCOS[2:]
def icone(n,d,k): T=Tela(); T.n=n; T.base=icone(n,d,0) if d=='B' and k else None; FUNC[n](T,k,d=='B'); return T
if __name__=='__main__':
    for d in'AB':
        os.makedirs(f'{AQUI}/{d}',exist_ok=True)
        for n in ARCOS:
            for k,q in enumerate(QUADROS):
                T=icone(n,d,k); T.img().save(f'{AQUI}/{d}/arco_{n}{q}.png')
                if n in LUZ: T.img(True).save(f'{AQUI}/{d}/arco_{n}{q}_brilho.png')
