"""Piglin Mutante guerreiro (modelo A corrigido) e as 3 opções de espada própria (27/12/2026).
A espada é uma figura 16x16: cada pixel tem o tamanho do pixel do bicho, e a mesma figura serve de ícone."""
from base27 import *
from base27 import _z,_t
from modelos27 import pele,couro,gP,gX,gO,cabeca,braco,perna,calca,PIG,machadao
from machadoes27 import OURO,COURO,PRESA,CABO,tom
TX['netherite_sword']=np.array(Image.open(io.BytesIO(_z.read(_t+'item/netherite_sword.png'))).convert('RGBA')).astype(float)
N=16; _y,_x=np.mgrid[0:N,0:N]; U=((_x+.5)+(N-.5-_y))/2**.5; W=((N-.5-_y)-(_x+.5))/2**.5
PEDRA=['#4d4654','#3a3541','#2a2530','#1c1822']; PAL=dict(ouro=OURO,couro=COURO,presa=PRESA,cabo=CABO,pedra=PEDRA)
ESC=dict(ouro='#75370f',pedra='#15101a',couro='#38190d',presa='#8d8a55',cabo='#281e0b')
def desenha(partes,sem=(),pinga=()):
    a=np.zeros((N,N,4)); g=np.zeros((N,N)); m=np.full((N,N),'',object)
    for mat,mk,gr,tm in partes:
        for y,x in zip(*np.where(mk)): a[y,x]=tom(PAL[mat],tm[y,x] if isinstance(tm,np.ndarray) else tm); g[y,x]=gr; m[y,x]=mat
    for x,y in sem: a[y,x]=0
    v=np.pad(a[...,3]>0,1); b=(a[...,3]>0)&~(v[:-2,1:-1]&v[2:,1:-1]&v[1:-1,:-2]&v[1:-1,2:])
    for y,x in zip(*np.where(b)): a[y,x]=cor(ESC[m[y,x]])
    for x,y,c in pinga: a[y,x]=cor(c)
    return a,g
def punho(): return [('couro',(abs(W)<1.2)&(U>1.5)&(U<7.5),2,np.where((U*1.4).astype(int)%2==0,2,0)),('ouro',(abs(W)<1.5)&(U<2.6),3,1)]
def facao():     # alarga para a ponta, um fio só
    t=np.clip((U-8)/11,0,1); mk=(U>7.6)&(U<19.6-W*.55)&(W>-1.7)&(W<1.9+t*3.2); return desenha(punho()+[('pedra',mk,2,np.where(W>0,0,2)),('ouro',mk&(W>.3+t*2.0),2,np.clip((1.9+t*3.2-W)/.9,0,3)),('ouro',(abs(U-7.7)<.9)&(abs(W)<2.6),4,2)])
def presa_():    # lâmina curva de sabre; a guarda é uma presa de verdade
    t=np.clip((U-7.5)/13.5,0,1); c=2.3*np.sin(np.pi*t)-.5; mk=(U>7)&(U<21.3)&(abs(W-c)<2.1*(1-t**4)+.55)
    return desenha(punho()+[('ouro',mk,2,np.clip((c+2-W)/1.1,0,3)),('presa',(abs(U-7.4-np.clip(abs(W+.4)-1,0,9)*.45)<1.15)&(W>-4.6)&(W<3.6),3,np.where(U>7.6,0,2))])
def quebrada():  # larga e reta, com a ponta partida em degraus
    mk=(U>7.6)&(U<np.where(W>1.2,18.8,np.where(W>-.8,15.6,17.2)))&(abs(W)<3.3); return desenha(punho()+[('ouro',mk,2,np.where(W>0,1,3)),('pedra',mk&(abs(W)<1.1),3,np.where(W>0,0,2)),('ouro',(abs(U-7.6)<.8)&(abs(W)<4.3),4,np.where(W>0,1,3))])
ESP=dict(a=facao(),b=presa_(),c=quebrada())
EID=dict(a='Facão: alarga para a ponta, com um fio só de ouro',b='Presa: lâmina curva, com uma presa de verdade na guarda',c='Partida: larga e reta, com a ponta quebrada')
def peca(ag,cx=3,cy=12):
    a,g=ag; a,g=a[::-1,::-1].transpose(1,0,2),g[::-1,::-1].T
    return [dict(p=(-g[y,x]/2,y-cy-.5,-(x-cx+.5)),t=(g[y,x],1,1),fs={f:a[y:y+1,x:x+1] for f in FC},luz=False) for y in range(N) for x in range(N) if a[y,x,3]>100]
def naomao(ag,x,y,r,e=1): q=P('mao',(x,y,0),r,peca(ag)); q['s']=e; return q
# ------------------------------------------------ peitoral conservado
a_peito=mist(reg('piglin',42,25,10,5),5,ordem=False)
def frente_():     # placa inteira, aberta em V no peito; a rachadura desce do V e uma borda está lascada
    a=gP('frente',15,10)
    for y in range(8):
        l=(7,7,7,5,5,3,3,1)[y]; a[y,7-l//2:8+l//2,3]=0
        for x in(6-l//2,8+l//2): a[y,x,:3]=cor('#a86a1a')[:3]
    for x,y in((7,8),(8,9)): a[y,x,:3]=cor('#5e2c0c')[:3]                          # rachadura curta
    for x,y in((3,3),(3,4),(2,5),(3,6)): a[y,x,:3]=cor('#7a3f10')[:3]              # risco de golpe
    for x,y in((13,9),(14,9),(14,8)): a[y,x,3]=0                                    # canto lascado
    for x,y in((12,9),(13,8),(14,7)): a[y,x,:3]=cor('#a86a1a')[:3]
    return a
def tras_():
    a=gP('tras',15,10)
    for x,y in((4,9),(5,9),(5,8),(6,9)): a[y,x,3]=0
    for x,y in((3,9),(4,8),(5,7),(6,8),(7,9)): a[y,x,:3]=cor('#a86a1a')[:3]
    for x,y in((9,2),(10,3),(10,4),(11,5)): a[y,x,:3]=cor('#7a3f10')[:3]
    return a
def peitoral():
    k=K(gP,15,10,10,0,-9.6,0,inf=.25); k['fs']={'frente':frente_(),'tras':tras_(),'dir':gP('dir',10,10),'esq':rasga(gP('esq',10,10),'baixo',0,1,4)}
    ti=lambda x:K(gP,4,1,10,x,-9.62,0,inf=.25); return [k,ti(-5.4),ti(5.4)]
def guerreiro(ag=None,tronco=8,braco1=(-30,12),braco2=(12,-14),pun=(38,0,-14),cab=(-12,0,0)):
    om=K(gO,5,6,5,0,-2.2,0,inf=.9,so=('frente','tras','dir','esq','cima'))
    return V([P('c',(0,-10,0),(6,0,0),[K(couro,10,5,6,0,-5,0),K(gX,10,3,6,0,-3,0,so=('frente','tras','dir','esq'),inf=.6)],[
      P('t',(0,-4,0),(tronco,0,0),[K(pele,14,9,9,0,-9,0,frente=lambda q:pinta(q,(6,1,2,6,'#c67d60'))),K(a_peito,7,6,1,0,-8.6,-4.9,frente=lambda q:pinta(q,(3,1,1,5,'#b7613f'))),K(pele,11,3,7,0,-1.5,0)]+peitoral(),[
        cabeca((0,-8.5,-4),cab),P('b1',(-10.6,-6,0),(braco1[0],0,braco1[1]),braco(-1,14),[naomao(ag,0,12,pun)] if ag else []),P('b2',(10.6,-6,0),(braco2[0],0,braco2[1]),braco(1,14)+[om])])]),
      P('pd',(-3.6,-11,0),(8,0,4),perna(11)+[calca(5,5,('baixo',0,3,2))]),P('pe',(3.6,-11,0),(-8,0,-4),perna(11)+[calca(5,9,('baixo',0,3,5),furos=(('frente',1,4,((0,2),(-1,3),(0,2))),))])],s=1.35)
# ------------------------------------------------ golpe e prancha
POSES=[('Parado',6,dict(tronco=8,braco1=(-30,12),braco2=(12,-14),pun=(38,0,-14),cab=(-12,0,0))),('Ergue a espada',5,dict(tronco=-8,braco1=(-150,10),braco2=(-24,-20),pun=(24,0,0),cab=(2,8,0))),('Segura',2,dict(tronco=-10,braco1=(-155,10),braco2=(-28,-20),pun=(20,0,0),cab=(4,8,0))),
    ('Corta para baixo',2,dict(tronco=20,braco1=(-84,2),braco2=(16,-20),pun=(50,0,0),cab=(-24,-4,0))),('Fim do golpe',6,dict(tronco=28,braco1=(-48,-2),braco2=(24,-22),pun=(52,0,-6),cab=(-32,-6,0)))]
RECOMENDADA='a'
def prancha():
    import gerar27 as G, modelos27 as M, machadoes27 as H
    L=(340,350); m=14; nc=7; WW=nc*(L[0]+m)+m; cx=lambda i:m+i*(L[0]+m); bl=[]; cor_=(255,210,90)
    im=Image.new('RGB',(WW,96+L[1]+8),G.ESC); d=ImageDraw.Draw(im); G.texto(d,(m,12),'Piglin Mutante, guerreiro: peitoral mais conservado e espada própria',32)
    antes,dep=PIG['a'],guerreiro(ESP[RECOMENDADA]); e=min(cabe(x,L,(0,35,205)) for x in(antes,dep))
    for i,t in enumerate(('ANTES','','','DEPOIS','','','Com o Bárbaro, mesma escala')): G.texto(d,(cx(i),64),t,21 if i<6 else 18,(255,170,120) if i==0 else (120,230,140) if i==3 else cor_)
    for i,(ps,a) in enumerate([(p,a) for p in(antes,dep) for a in(0,35,205)]): G.cola(im,ps,cx(i),94,L,a,e)
    bar=M.barbaro(par=H.PARES['a'],pun=G.PUN['a']); a,b=[limites(p,25) for p in(dep,bar)]; wa,wb=a[1][0]-a[0][0],b[1][0]-b[0][0]; topo=min(a[0][1],b[0][1]); pe=max(a[1][1],b[1][1]); k=min((L[0]-24)/(wa+wb+3),(L[1]-24)/(pe-topo)); w1=int((wa+3)*k)+10
    for p,q,x,w in((dep,a,0,w1),(bar,b,w1,L[0]-w1)): im.paste(foto(p,25,k,(w,L[1]),centro=((q[0][0]+q[1][0])/2,(topo+pe)/2)),(cx(6)+x,94))
    bl.append(im); im=Image.new('RGB',(WW,34),G.ESC); d=ImageDraw.Draw(im)
    for i,t in enumerate(('Frente','Três quartos','Três quartos, outro lado','De lado','Costas','Em 3D e na mão do jogador','Ícone no inventário')): G.texto(d,(cx(i),6),t,20,cor_)
    bl.append(im); quem={q:guerreiro(ESP[q]) for q in 'abc'}; ys=(0,35,-35,-90,205); e=min(cabe(x,L,ys) for x in quem.values())
    for q in 'abc':
        im=Image.new('RGB',(WW,L[1]+56),G.ESC); d=ImageDraw.Draw(im); x=m+G.texto(d,(m,6),q.upper(),30,(120,230,140))+14; G.texto(d,(x,10),EID[q],24); y=46
        for i,a in enumerate(ys): G.cola(im,quem[q],cx(i),y,L,a,e)
        l=(L[0]//2,L[1]); solo=G.V3(peca(ESP[q])); G.cola(im,solo,cx(5),y,l,62,6.6)
        s='steve'; j=[P('c',(0,0,0),(0,0,0),[B(s,(0,0),-4,-8,-4,8,8,8),B(s,(16,16),-4,0,-2,8,12,4)],[P('bd',(-5,2,0),(-28,0,3),[B(s,(40,16),-3,-2,-2,4,12,4)],[naomao(ESP[q],-1,9,(38,0,0),.85)]),P('be',(5,2,0),(8,0,-3),[B(s,(32,48),-1,-2,-2,4,12,4)])]),P('pd',(-1.9,12,0),(6,0,0),[B(s,(0,16),-2,0,-2,4,12,4)]),P('pe',(1.9,12,0),(-6,0,0),[B(s,(16,48),-2,0,-2,4,12,4)])]
        G.cola(im,j,cx(5)+l[0],y,l,-50,cabe(j,l,(-50,),m=14)); d=ImageDraw.Draw(im); d.rectangle((cx(6),y,cx(6)+L[0]-1,y+L[1]-1),fill=(198,198,198)); fila=(TX['golden_sword'],TX['netherite_sword'],ESP[q][0])
        G.texto(d,(cx(6)+12,y+8),'tamanho normal',17,(50,50,50),False); G.texto(d,(cx(6)+12,y+82),'ampliado: ouro, netherita e a nossa',16,(50,50,50),False)
        for i,a in enumerate(fila): G.casa(im,cx(6)+18+i*42,y+36,a,32); G.casa(im,cx(6)+30+(i%2)*160,y+112+(i//2)*122,a,96)
        bl.append(im)
    bl.append(G.anima('piglin-ataque-espada',[(t,n,{**k,'ag':ESP[RECOMENDADA]}) for t,n,k in POSES],-55,'Golpe com a espada recomendada ('+RECOMENDADA.upper()+')',guerreiro))
    im=Image.new('RGB',(WW,sum(b.height for b in bl)),G.ESC); y=0
    for b in bl: im.paste(b,(0,y)); y+=b.height
    im.save(f'{AQUI}/piglin-guerreiro.png')
if __name__=='__main__': prancha()
