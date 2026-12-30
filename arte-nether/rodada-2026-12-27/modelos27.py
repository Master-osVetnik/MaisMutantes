"""Formas da rodada de 27/12/2026. Chão em y=24; dentro de V(...) o chão é y=0 e para cima é negativo."""
from base27 import *
from nether2 import mao,pernas,item
# ================================================================ PARTE 1
def olho(l,s,branco='#ffffff',iris='#3a1208',osso='#6b2c14'):
    """olho fundo na quina do rosto: aparece de frente e de lado. l: lado; s: tamanho do pixel da cabeça"""
    a=np.array([[cor(osso)]*3,[cor(branco),cor(iris),cor(osso)]]); a=a if l<0 else a[:,::-1]; b=np.array([[cor(osso)]*2,[cor(branco),cor(osso)]]); 
    q=P('olho%d'%l,(l*5*s,-6*s,-4*s),(0,0,0),[dict(p=(0 if l<0 else -3*s,-0,-.12*s),t=(3*s,2*s,.12*s),fs={'frente':a},luz=True),
        dict(p=(-.12*s if l<0 else 0,0,-.12*s),t=(.12*s,2*s,2*s),fs={'dir':b[:,::-1],'esq':b},luz=True)]); return q
def machado(l,rx,rz,cabo):
    """o mesmo machado, do mesmo tamanho, espelhado pelo cabo: a lâmina passa a olhar para a frente do bicho. cabo: linha da figura que fica na mão"""
    a=TX['golden_axe'][::-1,::-1].transpose(1,0,2); q=P('mao',(2.5*l,20,0),(rx,0,rz*l),figura(a,(14.5-cabo+.5,cabo+.5))); q['s']=38/16; return q
def machadao(ag,x,y,rx,rz,e=1.45):
    import machadoes27 as H; q=P('mao',(x,y,0),(rx,0,rz),H.peca(ag)); q['s']=e; return q
def barbaro(depois=True,frente=True,corpo=(21,0,0),braco=(-46,-14),pun=(36,30),cab=(0,5,-8),cabo=11,par=None):
    """o Bárbaro aprovado (barbaro4.py, dois machados); depois=True muda só presas e olhos"""
    b_='piglin_brute'; pd='gilded_blackstone'; nt='netherite_layer_1'; s=(3.3,1.75,3.1); br=(2.5,2.25,2.5); h=1.45
    bloco=lambda tx,x,y,z,l: dict(tx=tx,uv=(0,0),t0=(1,1,1),face=(0,0,16,16),p=(x,y,z),t=(l,l,l))
    def ouro(tx,uv,x,y,z,w,hh,d,s,g,esp): b=B(tx,uv,x,y,z,w,hh,d,s,esp); b['p']=tuple(q-g for q in b['p']); b['t']=tuple(q+2*g for q in b['t']); return b
    chifre=lambda n,x,y,z,rx,rz,l: P('ch'+n,(x,y,z),(rx,0,rz),[B('hoglin',(10,13),-1,-11,-1,2,11,2,(1.5,l,1.5))])
    cab=pcab(b_,h,(-1-corpo[0],0,0),cab,3.4)
    if depois:
        cab['c']=cab['c'][:2]                       # as presas antigas subiam 10 pixels, na frente dos olhos: agora saem para os lados e param abaixo deles
        cab['f']+=[olho(-1,h),olho(1,h)]+[P('pr%d'%l,(l*2.6*h,-.4*h,-5*h),(12,0,l*34),[B(b_,(2,4) if l>0 else (2,0),-.5,-2,-.5,1,2,1,(1.5*h,1.75*h,1.5*h))]) for l in(-1,1)]
    omb=lambda l: P('om%d'%l,(16.5*l,0,0),(0,0,14*l),[bloco(pd,-5.5,-6,-5.5,11)],[chifre('a%d'%l,3*l,-5,0,0,24*l,1.1),chifre('b%d'%l,-2.5*l,-5,3,0,6*l,.75)])
    a=lambda l: P('b%d'%l,(16*l,5,0),(braco[0],0,braco[1]*l),pbra(b_,l,br)+[ouro(nt,(40,16),-3 if l<0 else -1,-2,-2,4,12,4,br,.9,l>0)],[machadao(par[0 if l<0 else 1],2.5*l,20,pun[0],pun[1]*l) if par else machado(l,*pun,cabo) if frente else dict(mao(21,'golden_axe',0,38,2.5*l),r=(0,0,30*l))])
    return [P('c',(0,2.6-21*np.cos(np.radians(corpo[0])),10.5-21*np.sin(np.radians(corpo[0]))),corpo,ptro(b_,s),[cab,omb(-1),omb(1),a(-1),a(1),*[P('es%d'%i,(0,y,6),(55,0,0),[B('hoglin',(10,13),-1,-11,-1,2,11,2,(1.6,k,1.6))]) for i,(y,k) in enumerate(((3,.9),(9,.8),(15,.6)))]])]+pernas(b_,(2.3,1.55,2.3),7.5,5.4,5)
def zumbi(corpo=(26,0,-6),dir_=(-52,0,8),esq=(-58,0,-10),cab=(-18,0,12),pun=25,passo=0):
    """Piglin Zumbi com os braços trocados: direito menor com a espada, esquerdo é o bração. O quadril fica parado; os ângulos servem às animações"""
    a=np.radians(corpo[0]); return _zumbi((0,10-15.6*np.cos(a),7.8-15.6*np.sin(a)),corpo,dir_,esq,cab,pun,passo)
def _zumbi(piv,corpo=(26,0,-6),dir_=(-52,0,8),esq=(-58,0,-10),cab=(-18,0,12),pun=25,passo=0):
    p='zombified_piglin'
    return [P('c',piv,corpo,ptro(p,(1.8,1.3,1.7)),[pcab(p,1.35,cab,(-1,0,-4),1.6),
       P('b1',(-9,2,0),dir_,pbra(p,-1,(1.05,1.25,1.05)),[mao(12,'golden_sword',pun,24,-1)]),P('b2',(9,3,0),esq,pbra(p,1,(1.9,1.8,1.9)))])]+[P('pd',(-3.6,10,2),(14+passo,0,3),pper(p,-1,(1.4,1.2,1.4))),P('pe',(3.6,10,2),(-12-passo,0,-3),pper(p,1,(1.4,1.2,1.4)))]
# ================================================================ PIGLIN: guerreiro que cresceu e arrebentou a armadura de ouro
pele=mist(reg('piglin',40,25,16,6),3,ordem=False); couro=mist(reg('piglin',16,20,24,7),2,ordem=False); casco=mist(reg('piglin',40,31,16,1),1,1,2,ordem=False)
gP=nove(reg('gold_layer_1',20,21,8,9),1); gC=nove(reg('gold_layer_2',4,20,4,9),1); gO=nove(reg('gold_layer_1',44,20,4,5),1); gX=nove(reg('gold_layer_2',20,27,8,5),1)
def placa(w,h,mat,*r):     # pele de ouro com rasgos em sequência: (lado,lo,hi,semente)
    a=mat('frente',w,h)
    for q in r: a=rasga(a,*q)
    return a
def chapa(arr,x,y,z=0,rx=0,ry=0,rz=0,n='ch'):    # lasca solta de armadura, 1 pixel de grossura, centrada em x, topo em y
    h,w=arr.shape[:2]; c=[]
    for f,dz in(('frente',-.5),('tras',.5)): c.append(dict(p=(-w/2,0,-.5),t=(w,h,1),fs={f:arr if f=='frente' else arr[:,::-1]},luz=False))
    for j in range(h):           # beiradas da lasca, para ela ter grossura
        for i in range(w):
            if arr[j,i,3]<100: continue
            fs={}; q=arr[j:j+1,i:i+1]*[.78,.78,.78,1]
            if i==0 or arr[j,i-1,3]<100: fs['dir']=q
            if i==w-1 or arr[j,i+1,3]<100: fs['esq']=q
            if j==0 or arr[j-1,i,3]<100: fs['cima']=q
            if j==h-1 or arr[j+1,i,3]<100: fs['baixo']=q
            if fs: c.append(dict(p=(-w/2+i,j,-.5),t=(1,1,1),fs=fs,luz=False))
    return P(n,(x,y,z),(rx,ry,rz),c)
def cabeca(p,r,presa=(18,-12)):
    q=pcab('piglin',1,r,p,1); q['c']=q['c'][:2]; q['f']+=[olho(-1,1),olho(1,1)]+[P('pr%d'%l,(l*2.6,-.3,-4.9),(presa[0],0,l*24),[K(liso('#ffefae','#f6e59a','#cdd08a'),1,3,1,0,-3,0)]) for l in(-1,1)]; return q
def braco(l,comp,g=5,antebraco=0): return [K(pele,g,comp,g,0,-2,0),K(casco,g,2,g,0,comp-2,0,inf=.12)]
def perna(comp,g=5): return [K(couro,g,4,g,0,0,0,inf=.1),K(pele,g,comp-2,g,0,0,0),K(casco,g,2,g,0,comp-2,0,inf=.12)]
def calca(g,h,*r,inf=.55,mat=gC,furos=(),so=('frente','tras','dir','esq')):     # perna de calça de ouro rasgada: cada lado com o seu rasgo
    fs={}
    for i,f in enumerate(so):
        a=mat(f,g,h)
        for q in r: a=rasga(a,q[0],q[1],q[2],q[3]+i*7)
        for ff,x,y,ls in furos:
            if ff==f: a=furo(a,x,y,ls)
        fs[f]=a
    k=K(mat,g,h,g,0,0,0,inf=inf,so=so); k['fs']=fs; return k
SG=[(18,1),(17,2),(16,2),(13,5),(12,6),(14,8),(15,7)]
def sword(rx,ry=0,rz=0,l=0,n=21): return P('esp',(0,l,0),(rx,ry,rz),figura(espada(n,SG),(3,n-4)))
def manga(g,h,sem,lados=('frente','tras','dir','esq')): 
    k=K(gO,g,h,g,0,-2.2,0,inf=.9,so=lados+('cima',)); 
    for i,f in enumerate(lados): k['fs'][f]=rasga(k['fs'][f],'baixo',0,3,sem+i)
    return k
PIG={}
# A: o peito cresceu e abriu o peitoral ao meio, como um colete
a_peito=mist(reg('piglin',42,25,10,5),5,ordem=False)
PIG['a']=V([P('c',(0,-10,0),(6,0,0),[K(couro,10,5,6,0,-5,0),K(gX,10,3,6,0,-3,0,so=('frente','tras','dir','esq'),inf=.6)],[
   P('t',(0,-4,0),(8,0,0),[K(pele,14,9,9,0,-9,0,frente=lambda q:pinta(q,(6,1,2,6,'#c67d60'),(1,7,5,1,'#b7613f'),(8,7,5,1,'#b7613f'))),K(pele,11,3,7,0,-1.5,0)],[
     chapa(placa(7,10,gP,('dir',0,2,4),('baixo',0,2,8)),-5.4,-9.6,-5.6,4,10,7,'pd'),chapa(placa(7,10,gP,('esq',0,2,11),('baixo',1,3,5)),5.4,-9.6,-5.6,4,-10,-7,'pe'),
     chapa(placa(9,10,gP,('baixo',0,2,2)),-7.6,-9.4,0,0,90,3,'ld'),chapa(placa(9,10,gP,('baixo',1,4,9)),7.6,-9.4,0,0,-90,-3,'le'),
     chapa(placa(14,9,gP,('baixo',1,4,6)),0,-9.4,5.2,0,180,0,'cs'),
     cabeca((0,-8.5,-4),(-12,0,0)),
     P('b1',(-9.6,-6,0),(-24,0,12),braco(-1,14),[sword(-8,0,-20,12)]),P('b2',(9.6,-6,0),(12,0,-14),braco(1,14)+[manga(5,6,3)])])]),
   P('pd',(-3.6,-11,0),(8,0,4),perna(11)+[calca(5,5,('baixo',0,3,2))]),P('pe',(3.6,-11,0),(-8,0,-4),perna(11)+[calca(5,9,('baixo',0,3,5),furos=(('frente',1,4,((0,2),(-1,3),(0,2))),))])],s=1.35)
# B: as costas cresceram e a placa de trás estourou; o peitoral ficou pendurado na frente
b_costas=mist(np.concatenate([reg('piglin',26,8,10,4)*[.88,.8,.78,1],reg('piglin',40,25,10,5)*[.9,.82,.8,1]]),8,ordem=False)
PIG['b']=V([P('c',(0,-10,2),(18,0,0),[K(couro,9,5,6,0,-5,0),K(gX,9,3,6,0,-3,0,so=('frente','tras','dir','esq'),inf=.6)],[
   P('t',(0,-4,0),(26,0,0),[K(pele,12,9,8,0,-9,0),K(b_costas,13,8,7,0,-11,5),K(b_costas,9,4,5,0,-12.2,4),K(b_costas,8,5,5,0,-5,5.5)],[
     chapa(placa(10,11,gP,('baixo',0,4,3),('dir',0,2,4)),-.6,-7.5,-6.4,-24,0,-5,'pt'),
     chapa(placa(7,9,gP,('esq',0,3,14),('baixo',0,3,6)),3.9,-11,9.3,4,176,7,'c1'),chapa(placa(7,8,gP,('dir',0,3,15),('baixo',0,4,7)),-4,-10.6,9.3,4,-176,-9,'c2'),
     cabeca((0,-7,-6.5),(-38,0,0)),
     P('b1',(-8.6,-7,0),(-62,0,10),braco(-1,17)+[manga(5,5,8)],[sword(34,0,-14,15)]),P('b2',(8.6,-7,0),(-34,0,-14),braco(1,17))])]),
   P('pd',(-3.4,-11,2),(-10,0,5),perna(11)+[calca(5,8,('baixo',1,4,21))]),P('pe',(3.4,-11,2),(10,0,-5),perna(11)+[calca(5,4,('baixo',0,2,31))])],s=1.35)
# C: as pernas viraram pernas de saltador e rasgaram a calça; só metade do peitoral sobrou, na diagonal
def salto(l,rx):
    c=lambda g:np.cos(np.radians(g)); alt=9*c(rx)+8*c(rx+58)+4.6
    return P('p%d'%l,(l*4.2,-alt,1),(rx,0,-l*4),[K(pele,6,11,6,0,-1.5,0)],[P('j%d'%l,(0,9,-1.2),(58,0,0),[K(pele,5,10,5,0,-1.5,0)],[P('q%d'%l,(0,8,0),(-rx-58,0,l*4),[K(pele,4,4,4,0,-1.5,0),K(casco,5,2,7,0,2.6,-1.4)])])])
c1,c2=salto(-1,-40),salto(1,-26)
for q,sm,h in((c1,2,8),(c2,9,11)):
    k=K(gC,6,h,6,0,-1.5,0,inf=.6,so=('frente','tras','dir','esq','cima'))
    for i,f in enumerate(('frente','tras','dir','esq')): k['fs'][f]=rasga(k['fs'][f],'baixo',0,3,sm+i)
    q['c'].append(k)
PIG['c']=V([P('c',(0,-17.5,0),(16,0,0),[K(couro,8,8,1,0,-1,3.6,tras=lambda q:rasga(q,'baixo',0,3,4,'#4a2a1a'),frente=lambda q:rasga(q,'baixo',0,3,4,'#4a2a1a')[:,::-1],so=('frente','tras')),K(couro,9,5,6,0,-5,0),K(gX,9,3,6,0,-3.5,0,so=('frente','tras','dir','esq'),inf=.6)],[
   P('t',(0,-4,0),(6,0,0),[K(pele,11,8,7,0,-8,0,frente=lambda q:pinta(q,(1,6,4,1,'#b7613f'),(6,6,4,1,'#b7613f')))],[
     P('pt',(0,0,0),(0,0,0),[dict(K(gP,11,9,7,0,-8.2,0,inf=.6),fs={'frente':rasga(gP('f',11,9)*1,'esq',3,6,4),'esq':rasga(gP('e',7,9),'baixo',0,3,5),'tras':rasga(gP('t',11,9),'dir',4,7,6),'cima':rasga(gP('c',11,7),'esq',4,7,3)})]),
     cabeca((0,-7.5,-3),(-20,0,0)),
     P('b1',(-7.6,-6,0),(38,0,20),braco(-1,12,4),[sword(-30,168,0,10)]),P('b2',(7.6,-6,0),(-48,0,-16),braco(1,12,4)+[manga(4,6,5)])])]),c1,c2],s=1.35)
PIG_ID=dict(a='O peito cresceu e abriu o peitoral ao meio, como um colete',b='As costas cresceram e estouraram a placa de trás',c='As pernas viraram de saltador e rasgaram a calça')
# ================================================================ BLAZE
rB=reg('blaze',0,16,8,10); rC=reg('blaze',0,8,32,8)
vr=grad(rB,4); cb_=grad(rC,6)
def vara2(l,g=3,x=0,y=0,z=0): return K(vr,g,l,g,x,y,z,luz=True)
def bcab(l=12,p=(0,0,0),r=(0,0,0)):      # a mesma cabeça do jogo, com mais pixels
    m=l//2; oy=int(l*.42)
    def rosto(q): return pinta(q,(1,oy-1,3,1,'#c86a00'),(l-4,oy-1,3,1,'#c86a00'),(1,oy,2,2,'#ffffff'),(3,oy,1,2,'#2d0a08'),(l-3,oy,2,2,'#ffffff'),(l-4,oy,1,2,'#2d0a08'))
    return P('cabeca',p,r,[K(cb_,l,l,l,0,-l/2,0,luz=True,frente=rosto)])
def roda(n,raio,y,l,g=3,f=0,rx=0,rz=0,dy=0): return [P('r%d'%i,(np.sin(a)*raio,y+(i%2)*dy,np.cos(a)*raio),(0,np.degrees(a),0),[],[P('v',(0,0,0),(rx,0,rz),[vara2(l,g,0,-l/2)])]) for i in range(n) for a in[2*np.pi*i/n+f]]
BLZ={}
# A: redemoinho. As varas se multiplicaram e giram inclinadas, formando um funil embaixo da cabeça
BLZ['a']=V([P('t',(0,0,0),(5,0,-6),[],[bcab(12,(0,-47,0),(4,0,6)),P('a1',(0,-31,0),(0,0,0),[],roda(9,18,0,17,3,0,0,38)),P('a2',(.5,-20,0),(0,0,0),[],roda(7,11.5,0,15,3,.3,0,36)),P('a3',(1.2,-10,0),(0,0,0),[],roda(5,6.4,0,13,3,.1,0,32)),P('a4',(2,-1,0),(0,0,0),[],roda(3,2.4,0,11,2,.5,0,24))])],s=1.35)
# B: punhos. As varas se juntaram em feixes e viraram tronco, braços e dois punhos enormes
def feixe(nx,nz,l,g=4,vao=.4): e=g+vao; return [vara2(l,g,(i-(nx-1)/2)*e,0 if (i+j)%2==0 else 1,(j-(nz-1)/2)*e) for i in range(nx) for j in range(nz)]
def bbra(l): return P('b%d'%l,(l*11.5,-35,-1),(-24,0,-l*36),[vara2(14,4,-2.1,-3,0),vara2(14,4,2.1,-2,0)],[P('ab%d'%l,(0,12.5,0),(-46,0,l*34),[],[P('pu%d'%l,(0,-1,0),(0,0,0),feixe(3,3,16,5))])])
BLZ['b']=V([P('t',(0,0,0),(10,0,0),[],[P('tr',(0,-37,0),(0,0,0),[vara2(l,4,x,y,z) for x,z,l,y in((-6.6,0,13,-1),(-2.2,-2.2,18,0),(2.2,-2.2,18,0),(6.6,0,13,-1),(-2.2,2.2,20,-2),(2.2,2.2,20,-2))]),bcab(12,(0,-41,-5),(-10,0,0)),bbra(-1),bbra(1),P('ca',(0,-18,0),(6,0,0),[vara2(12,3,-2.2,0,-1.5),vara2(12,3,2.2,0,-1.5),vara2(17,3,0,1,1.8)])])],s=1.4)
# C: asas. As varas das costas cresceram e se abriram em leque
def asa(l): return P('as%d'%l,(l*6,-24,5),(0,-l*18,0),[],[P('w%d'%i,(l*(1+i*.9),i*1.2,i*.5),(0,0,l*a),[vara2(c,g,0,-c,0)]) for i,(a,c,g) in enumerate(((14,24,3),(32,30,3),(50,33,3),(68,30,3),(86,24,3),(104,17,3)))]+[P('x%d'%i,(l*(1+i),i,-1.6),(0,0,l*a),[vara2(c,3,0,-c,0)]) for i,(a,c) in enumerate(((24,14),(46,17),(68,16),(90,12)))])
BLZ['c']=V([bcab(12,(0,-24,0),(4,0,0)),asa(-1),asa(1),P('ca1',(0,-14,1),(0,0,0),[],roda(4,5,4,10,3,.78,0,0,1)),P('ca2',(0,-5,2),(0,0,0),[],roda(3,2.6,5,11,3,.2))],s=1.4)
BLZ_ID=dict(a='Redemoinho: as varas viraram um funil que gira',b='Punhos: as varas se juntaram em dois punhos enormes',c='Asas: as varas das costas se abriram em leque')
lava=mist(reg('magmacube',0,16,16,12),4,by=1,bx=2,ordem=False)
def nuc(w,h,d,x=0,y=0,z=0): return K(lava,w,h,d,x,y,z,luz=True)
# ================================================================ GHAST (pixel do mesmo tamanho do Ghast do jogo)
gB=mist(reg('ghast',0,17,16,15),7,by=1,bx=3,ordem=False); gT=mist(reg('ghast',0,2,8,11),8,by=1,bx=2,ordem=False)
LAG=['#e6f4f8','#cfe6ee','#a9cfdd','#7fb2c6']
def rosto(q,x0,y0,olhos=((0,6),(12,6)),boca=(6,9,6),trilha=0):
    ops=[]
    for ox,w in olhos: ops+=[(x0+ox,y0,w,1,'#9d9898'),(x0+ox+1,y0,w-2,1,'#5c5858'),(x0+ox+1,y0+1,w-2,1,'#c6c2c2')]
    bx,by,bw=boca; ops+=[(x0+bx,y0+by,bw,1,'#5c5858'),(x0+bx-1,y0+by+1,1,1,'#8d8888'),(x0+bx+bw,y0+by+1,1,1,'#8d8888')]     # boca com os cantos caídos: triste
    if trilha: ops+=[(x0+ox+w//2-1,y0+2,2,trilha,'#d8caca') for ox,w in olhos]
    return pinta(q,*ops)
def tentac(n,x,z,segs,rx=0,rz=0,y=0,cx=0,cz=0):    # segs: (comprimento, grossura); curva cx,cz a cada gomo
    def f(i): 
        if i>=len(segs): return []
        l,g=segs[i]; a=(rx,0,rz) if i==0 else ((cx[i-1] if isinstance(cx,tuple) else cx),0,(cz[i-1] if isinstance(cz,tuple) else cz)); return [P('t%s_%d'%(n,i),(x,y,z) if i==0 else (0,segs[i-1][0],0),a,[K(gT,g,l+(2 if g>4 else 1),g,0,-1 if g>4 else -.5,0)],f(i+1))]
    return f(0)[0]
GHA={}; lag=liso(*LAG[:3],sem=2)
def gota(x,y,z,k=1):
    ag=grad(np.array([[cor(c)]*2 for c in('#f4fbfd','#e2f2f7','#c6e2ec','#a9cfdd','#93c1d3')]),4); return P('go',(x,y,z),(0,0,0),[K(ag,2,2,2,0,0,0,luz=True),K(ag,4,2,4,0,1.5,0,luz=True),K(ag,7,6*k,6,0,3,0,luz=True),K(liso('#93c1d3','#7fb2c6',sem=6),5,1,4,0,3+6*k,0,luz=True)])
# A: chorão. Pesado de tanto chorar: corpo em forma de gota e lágrimas enormes
GHA['a']=V([P('c',(0,-14,0),(5,0,0),[K(gB,19,6,18,0,-30,0),K(gB,24,10,22,0,-26,0,frente=lambda q:rosto(q,3,6,((0,6),(12,6)),(5,9,0))),K(gB,28,13,26,0,-17,0,frente=lambda q:pinta(q,(12,3,4,1,'#4c4848'),(11,4,1,1,'#4c4848'),(16,4,1,1,'#4c4848'))),K(gB,24,3,22,0,-5,0)],
   [P('l%d'%s,(s*6,-18.2,-11),(0,0,0),[K(lag,3,2,1.2,0,0,-.3,luz=True)],[P('l2',(0,1.3,-1.2),(0,0,0),[K(lag,3,1,3,0,0,-.2,luz=True),K(lag,3,14 if s<0 else 9,1.2,0,.5,-1.4,luz=True)],[gota(0,13 if s<0 else 8.5,-1.8,1)])]) for s in(-1,1)]+
   [tentac(str(i),(i%3-1)*8,(i//3-1)*7,((6,4),(5,3),(4,2)) if i%2 else ((5,4),(4,3)),0,0,-3,(i%3-1)*3,-(i%2)*5) for i in range(9)])])
# B: braços. Os tentáculos cresceram: dois na frente viraram braços, os outros se arrastam compridos
def longo(n,x,z,rx,rz,cx,cz,g=4,k=1): return tentac(n,x,z,((9*k,g),(9*k,g),(8*k,max(g-1,2)),(8*k,max(g-1,2)),(6*k,max(g-2,2))),rx,rz,-1,cx,cz)
GHA['b']=V([P('c',(0,-30,0),(-8,0,0),[K(gB,22,20,22,0,-20,0,frente=lambda q:rosto(q,2,8,((0,6),(12,6)),(6,8,6),5))],[
   tentac('E',9,-5,((10,7),(11,7),(11,6),(9,6),(6,5)),-24,-56,-3,(-14,-22,-34,-30),(24,30,18,0)),tentac('D',-9,-5,((10,7),(11,7),(11,6),(9,6),(6,5)),-24,56,-3,(-14,-22,-34,-30),(-24,-30,-18,0)),
   longo('1',-7,7,24,8,(-4,10,14,10),(-6,-4,4,6)),longo('2',7,7,24,-8,(-4,10,14,10),(6,4,-4,-6)),longo('3',0,7,18,0,(2,8,14,12),(3,-3,3,3)),longo('4',-4,0,6,4,(4,8,8,6),(-3,-3,3,3),4,.85),longo('5',4,0,6,-4,(4,8,8,6),(3,3,-3,-3),4,.85)])])
# C: balão. Inchou de ar e fogo, bochechas cheias, prestes a soltar a bola
def bic(q):
    h,w=q.shape[:2]; m=w//2; return pinta(q,(m-9,5,6,1,'#4c4848'),(m-10,6,2,1,'#8d8888'),(m+3,5,6,1,'#4c4848'),(m+8,6,2,1,'#8d8888'),(m-8,6,4,1,'#c6c2c2'),(m+4,6,4,1,'#c6c2c2'))
gR=mist(reg('ghast',0,17,16,15)*[1,.94,.94,1],9,by=1,bx=3,ordem=False)
GHA['c']=V([P('c',(0,-7,0),(-7,0,0),[K(gB,26,28,26,0,-29,0),K(gB,32,20,24,0,-25,0),K(gB,24,20,32,0,-25,0,frente=bic),K(gB,20,32,20,0,-31,0)],[
   P('bo%d'%s,(s*9.5,-12.5,-15.5),(0,-s*12,0),[K(gR,11,10,6,0,-5,0),K(gR,8,7,9,0,-3.5,0)]) for s in(-1,1)]+[P('bic',(0,-12,-16.5),(0,0,0),[K(gB,8,8,3,0,-4,0,frente=lambda q:pinta(q,(1,1,6,6,'#4c4848'))),nuc(5,5,4,0,-2.5,-.8)])]+[tentac(str(i),(i%3-1)*7,(i//3-1)*7,((4,3),(3,2)) if i%2 else ((3,3),(2,2)),(i//3-1)*14,-(i%3-1)*14,-1) for i in range(9)])])
GHA_ID=dict(a='Chorão: ficou pesado de tanto chorar; lágrimas enormes',b='Abraço: os tentáculos cresceram e dois viraram braços',c='Balão: encheu as bochechas para soltar a bola de fogo')
# ================================================================ CUBO DE MAGMA (pixel do cubo médio do jogo)
crosta=mist(reg('magmacube',0,8,32,8)*[1.3,1.3,1.3,1],5,by=2,bx=2,ordem=False)
def olhos_m(w,y,l=5,d=3):   # os olhos do jogo: laranja em cima, amarelo embaixo
    return lambda q: pinta(q,*[o for x in(d,w-d-l) for o in((x,y,l,2,'#d04a12'),(x,y+2,l,2,'#f3b94a'),(x+(l-3 if x==d else 0),y+2,3,2,'#fdee72'))])
MAG={}
def cubo(l,h=None,d=None,x=0,y=0,z=0,**k): return K(crosta,l,h or l,d or l,x,y,z,**k)
# A: mola. As camadas se esticaram e mostram a lava; a cabeça se debruça para despencar em cima
def mola(i,fim):
    A=((-6,-4,20,3),(8,7,18,3),(12,-8,17,3),(10,6,16,3))
    if i==len(A): return fim
    rx,rz,l,h=A[i]; return [P('m%d'%i,(0,-(h+5) if i else -7,0),(rx,0,rz),[cubo(l,h,l,0,-h,0),nuc(l-6,6.4,l-6,0,-.6,0)],mola(i+1,fim))]
MAG['a']=V([P('b',(0,0,0),(0,0,0),[cubo(24,4,24,0,-4,0)],mola(0,[P('cab',(0,-8,-1),(-14,0,0),[nuc(11,6.5,11,0,-1,0),cubo(20,15,20,0,-15,0,frente=olhos_m(20,4))])]))],s=1.15)
# B: bocão. O cubo se abriu ao meio e virou boca, com a lava lá dentro
MAG['b']=V([P('b',(0,0,0),(0,0,0),[cubo(28,3,28,0,-3,0),cubo(28,7,3,0,-10,-12.5),cubo(28,7,3,0,-10,12.5),cubo(3,7,22,-12.5,-10,0),cubo(3,7,22,12.5,-10,0),nuc(22,5,22,0,-8.5,0),nuc(22,4,3,0,-12,11)],[
   P('cab',(0,-10.5,13),(-27,0,0),[cubo(28,14,28,0,-15.4,-13,frente=olhos_m(28,4,6,4)),nuc(22,1.6,22,0,-1.6,-13),nuc(20,4,5,0,-2,0)]),
   *[P('fio%d'%i,(x,-20 if z<0 else -17,z),(0,0,0),[nuc(g,13 if z<0 else 10,g)]) for i,(x,z,g) in enumerate(((-8,-6,2),(9,-4,3),(-10,3,2)))]])],s=1.15)
# C: punhos. Os pedaços que ele soltaria ao se dividir ficaram presos por lava e viraram punhos
def bmag(l): return P('b%d'%l,(l*14,-23,-1),(-30,0,-l*34),[nuc(6,8,6,0,-2,0),cubo(11,10,11,0,-4,0)],[P('ab%d'%l,(0,6,0),(-10,0,l*24),[nuc(6,9,6,0,-1,0),cubo(9,4,9,0,3.2,0)],[P('pu%d'%l,(0,8,0),(40,0,l*10),[cubo(15,13,15,0,0,0)])])])
MAG['c']=V([P('c',(0,-6,3),(10,0,0),[cubo(24,13,20,0,-26,0,frente=olhos_m(24,5,5,4)),nuc(18,3,15,0,-13.2,0),cubo(22,6,18,0,-10.4,0),nuc(14,3.4,11,0,-4.6,0)]),bmag(-1),bmag(1),*[P('p%d'%l,(l*6,-6,4),(0,0,0),[cubo(9,6,10)]) for l in(-1,1)]],s=1.15)
MAG_ID=dict(a='Mola: as camadas se esticaram e ele despenca em cima',b='Bocão: abriu ao meio e virou uma boca de lava',c='Punhos: os pedaços que ele soltaria viraram dois punhos')
# ================================================================ STRIDER
sP=mist(reg('strider',34,17,30,12),6,by=1,bx=3,ordem=False); sC=mist(reg('strider',19,1,10,11),7,by=1,bx=3,ordem=False)
sR=mist(reg('strider',0,36,16,6),8,ordem=False); sF=grad(reg('strider',0,38,12,14),9); sG=mist(reg('strider',0,46,15,6),9,ordem=False)
PELO=np.array([[cor(c)]*2 for c in('#ad4038','#a63c36','#ad4038','#a94a42','#b9655a','#cca381','#e6c6a4','#f8e0c0')])
pl=grad(PELO,3)
def srosto(w,y,boca=None,e=1):   # olhos e boca caída do Strider
    b=boca or w-6; m=(w-b)//2
    return lambda q: pinta(q,(e,y,2,2,'#ffffff'),(e+2,y,2,2,'#000000'),(w-e-2,y,2,2,'#ffffff'),(w-e-4,y,2,2,'#000000'),(m,y+3,b,1,'#451414'),(m-1,y+4,3,1,'#451414'),(w-m-2,y+4,3,1,'#451414'),(m-2,y+5,2,1,'#5c1e1e'),(w-m,y+5,2,1,'#5c1e1e'))
def fio(n,x,y,z,l,rx,rz,g=1): return P('fi'+n,(x,y,z),(rx,0,rz),[K(pl,g,l,g)])
def fios(w,h,z=(-5,1,6),l=(10,8,9)): return [fio('%d%d'%(s,i),s*w/2,-h+3+i*3,z[i],l[i],0,-s*(68-i*14)) for s in(-1,1) for i in range(3) if z[i]<99]
STR={}
# A: pernalta. Pernas enormes, com o joelho acima do corpo, para atravessar lava funda
def pern(l,rx): 
    c=lambda g:np.cos(np.radians(g)); return P('p%d'%l,(l*7,-26,0),(rx,0,l*-140),[K(sR,6,15,6,0,-2,0)],[P('j%d'%l,(0,12,0),(0,0,l*(140-8)),[K(sF,5,34,5,0,-2,0),K(sR,7,6,7,0,-4,0)],[P('pe%d'%l,(0,31,0),(-rx,0,l*8),[K(sG,8,3,10,0,0,-1)])])])
STR['a']=V([P('c',(0,-23,0),(4,0,0),[K(sP,17,14,17,0,-14,0,frente=srosto(17,7),cima=sC('cima',17,17))],fios(17,14,(-7,99,7))),pern(-1,0),pern(1,0)],s=1.3)
# B: cabeludo. Os pelos ralos viraram uma cabeleira que cobre tudo, menos o rosto
def cabelo():
    g=np.random.default_rng(12); r=[]
    for lado,(yaw,w,z) in enumerate(((0,18,9),(90,18,9),(180,18,9),(-90,18,9))):
        for cam,(y0,base,inc,dz) in enumerate(((-13,14,7,.2),(-18.2,12,17,.2))):
            for i in range(5):
                x=(i-2)*3.8; l=base+int(g.integers(-3,4)); f=inc+int(g.integers(-3,4))
                if lado==0:       # franja aberta no meio, para o rosto aparecer
                    if cam==0 and abs(i-2)<2: continue
                    x=x*1.22; f=4
                    l={0:l,1:5,2:4,3:5,4:l}[i] if cam==1 else l
                r.append(P('h%d%d%d'%(lado,cam,i),(0,0,0),(0,yaw,0),[],[P('k',(x,y0,-z-dz),(-f,0,-(i-2)*3),[K(pl,4,l,2,0,0,-.8),K(liso('#f8e0c0','#e6c6a4',sem=i),2,2,1,int(g.integers(-1,2)),l,-.8)])]))
    return r+[P('tp%d'%i,(x,-18.4,z),(rx,0,rz),[K(mist(PELO[:3],2,ordem=False),7,3,7,0,-2,0)]) for i,(x,z,rx,rz) in enumerate(((-5,-4,0,-8),(5,-4,0,8),(-4,5,0,-6),(5,4,6,6),(0,0,0,0)))]
STR['b']=V([P('c',(0,-12,0),(4,0,0),[K(sP,18,18,18,0,-18,0,frente=srosto(18,9,8,3))],cabelo()),*[P('p%d'%l,(l*5,-14,0),(l*7,0,-l*3),[K(sF,6,12,6)],[P('f',(0,11,0),(-l*7,0,l*3),[K(sG,8,3,9,0,0,-1)])]) for l in(-1,1)]],s=1.3)
# C: barcaça. Corpo largo e achatado, com a boca caída de ponta a ponta: um barco vivo
STR['c']=V([P('c',(0,-10,0),(3,0,0),[K(sP,34,10,28,0,-15,0,frente=srosto(34,4,24)),K(sC,28,3,24,0,-17.5,.5),K(sP,30,5,25,0,-5.5,0),K(sP,28,3,4,0,-4.5,-13.6)],fios(34,14,(-8,1,9),(12,10,11))),*[P('p%d'%l,(l*9,-12,1),(l*6,0,-l*7),[K(sF,9,10,9)],[P('f',(0,9,0),(-l*6,0,l*7),[K(sG,12,3,13,0,0,-1.5)])]) for l in(-1,1)]],s=1.3)
STR_ID=dict(a='Pernalta: pernas enormes, com o joelho acima do corpo',b='Cabeludo: os pelos viraram uma cabeleira',c='Barcaça: corpo largo e boca de ponta a ponta')
