"""Blaze Mutante com a roda (27/12/2026): parte do desenho de nether5.py, sem punhos e sem magma. Pixels de um tamanho só."""
from base27 import *
from modelos27 import vara2,bcab
nB=mist(reg('nether_bricks',0,0,16,16),3,by=2,bx=4,ordem=False)
FOGO={'1':'#fff7b0','2':'#ffd83d','3':'#f79a12','4':'#d9600a'}
def chama(n='a'):   # figura de chama de 1 pixel de grossura; pé na origem
    d=dict(a=('..4..','.44..','.434.','43334','43234','42124','.323.'),b=('.4.','.44','433','424','.3.'))[n]; w,h=len(d[0]),len(d)
    return [dict(p=(x-w/2,y-h,-.5),t=(1,1,1),fs={f:np.array([[cor(FOGO[d[y][x]])]]) for f in FC},luz=True) for y in range(h) for x in range(w) if d[y][x]!='.']
def roda_(giro,n=16,anel=8.5,ling=(11,7),g=2,fogo=2,esp=2,peso=None):
    """roda atrás da cabeça: anel escuro e varas para fora; fogo: uma chama a cada tantas varas; peso(a): quanto a vara cresce naquele lado"""
    r=[]
    for i in range(16): a=2*np.pi*i/16; r.append(P('an%d'%i,(np.sin(a)*anel,-np.cos(a)*anel,0),(0,0,np.degrees(a)),[K(nB,4,esp,2,0,-esp/2,0,inf=.06*(i%2))]))
    for i in range(n):
        a=2*np.pi*i/n+np.radians(giro); l=ling[i%len(ling)]; l=max(3,round(l*(peso(a) if peso else 1))); r0=anel+esp/2+.6
        r.append(P('rv%d'%i,(np.sin(a)*r0,-np.cos(a)*r0,0),(0,0,np.degrees(a)),[vara2(l,g,0,-l)],[P('ch',(0,-l+1.2,0),(0,0,0),chama('a' if l>8 else 'b'))] if fogo and i%fogo==0 and l>4 else []))
    return P('sol',(0,-7,8.5),(0,0,0),[],r)
def volta(n,raio,y,l,giro,g=2,incl=0,tomba=0,nome='v'):   # varas em pé num anel que gira
    return [P(nome+'%d'%i,(np.sin(a)*raio,y+(i%2)*1.5,np.cos(a)*raio),(0,np.degrees(a),0),[],[P('q',(0,0,0),(incl,0,tomba),[vara2(l,g)])]) for i in range(n) for a in[2*np.pi*i/n+np.radians(giro)]]
def ar(t,pts):    # fumaça e brasa leves, subindo
    c=[]
    for i,(x,y,z,k) in enumerate(pts): f=(t+i*.37)%1; m=liso('#4a4648','#5d585a',sem=i) if k else liso('#f79a12','#ffd83d',sem=i); l=2 if k else 1; c.append(P('ar%d'%i,(x+np.sin(6.28*(t+i*.3)),y-7*f,z),(0,20*i,0),[K(m,l,l,l,0,0,0,luz=not k)]))
    return c
FAIXA=lambda: [K(nB,11,2,11,0,-10.3,0),K(nB,2,5,2,0,-13.2,-5)]
def blaze(op,t=0,faixa=False):
    cab=bcab(10,(0,-7.4,0),(3,0,0)); cab['c']+=[dict(k,p=(k['p'][0],k['p'][1]+5.4,k['p'][2])) for k in FAIXA()] if faixa else []; g=45*t
    if op=='a': corpo=volta(4,4.2,.5,10,90*t,3,0,0,'x')+volta(4,3.4,11,9,45-90*t,3,0,0,'y')+volta(3,2.2,21,8,120*t,2,0,0,'z'); s=roda_(g,peso=lambda a:.9+.1*np.cos(a)); fu=((-7,20,2,1),(7,14,-3,0),(4,30,3,1),(-4,28,-4,0),(8,26,0,0))
    if op=='b': corpo=volta(8,11,5,10,90*t,2,0,8,'x')+volta(6,6,16,10,-60*t,2,0,-8,'y')+volta(1,0,26,6,0,2,0,0,'z'); s=roda_(g,ling=(9,6),fogo=4,peso=lambda a:.85+.2*np.cos(a)); fu=((-8,24,2,1),(5,16,-5,0),(4,32,3,1),(-5,30,-4,0))
    if op=='c': corpo=volta(7,3.6,0,17,360/7*t,2,29,0,'x')+volta(5,2.6,.5,23,-72*t,2,14,0,'y'); s=roda_(g,ling=(12,8),peso=lambda a:.66+.42*np.cos(a)); fu=((-10,26,2,1),(9,22,-4,0),(3,34,3,1),(-5,33,-4,0))
    return V([P('c',(0,-10+1.2*np.sin(2*np.pi*t),0),(0,0,0),[],[cab,s]+corpo+ar(t,fu))],s=1.4)
ID=dict(a='Coluna: varas grossas juntas, uma embaixo da outra; roda inteira',b='Dois anéis: as varas giram em volta, como no Blaze do jogo; roda menor',c='Leque: varas compridas abrindo para baixo; roda maior em cima, menor embaixo')
