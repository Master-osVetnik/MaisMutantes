#!/usr/bin/env python3
"""Golpes do Golem de Ferro Mutante (só desenho): pedrada e batida.
Uso: source ambiente.sh; $PY golpes_golem.py [pedrada|batida|gif] (sem nada, faz tudo). Os ângulos ficam em POSES.
A pedra não faz parte do corpo. Nenhum bloco do mundo quebra: só partículas e uma marca que some."""
from golem_final import *
from golem_final import _no_
import math,random,subprocess,tempfile
from comum import _le
_le('steve','entity/player/wide/steve')
# ---- juntar cenas (de v3-zumbi/golpes_comum.py)
def junta(*ms):
    W=max(m['tam'][0] for m,_,_ in ms); y=0; ps=[]; TT=[]; BB=[]
    for m,T,B in ms:
        q=copy.deepcopy(m['p'])
        vis=set()
        for c in gerar.caixas(q):
            if id(c) not in vis: vis.add(id(c)); c['uv']=(c['uv'][0],c['uv'][1]+y)
        e=lambda a:np.concatenate([a,np.zeros((a.shape[0],W-a.shape[1],4))],1); TT.append(e(T)); BB.append(e(B)); y+=T.shape[0]; ps+=q
    return dict(tam=(W,y),p=ps),np.concatenate(TT),np.concatenate(BB)
def lugar(mTB,p=(0,0,0),r=(0,0,0)): m,T,B=mTB; return dict(tam=m['tam'],p=[P('lugar',p,r,[],m['p'])]),T,B
def visivel(mTB,yaw,esc,S=1600,pitch=14):
    """como foto(), mas esconde o que está dentro do chão"""
    m,T,B=mTB; img=np.zeros((S,S,3))+FUNDO; zb=np.full((S,S),1e9); mk=np.zeros((S,S),bool); W=gerar.rot((pitch,0,0))@gerar.rot((0,yaw,0))
    for o,a,b,(tu,tv,tw,th) in gerar.quads(m['p']):
        oy,ay,by=o[1],a[1],b[1]; o=W@(o-np.array([0,2.,0])); a=W@a; b=W@b; n=np.cross(a,b); n=n/(np.linalg.norm(n)+1e-9); p=np.array([o,o+a,o+a+b,o+b])*esc+S/2
        x0,y0=np.maximum(np.floor(p[:,:2].min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(p[:,:2].max(0)).astype(int),S); det=a[0]*b[1]-a[1]*b[0]
        if x1<=x0 or y1<=y0 or abs(det)<1e-6 or not tw*th: continue
        yy,xx=np.mgrid[y0:y1,x0:x1]; px=(xx+.5-S/2)/esc-o[0]; py=(yy+.5-S/2)/esc-o[1]; s=(px*b[1]-py*b[0])/det; t=(a[0]*py-a[1]*px)/det; z=o[2]+s*a[2]+t*b[2]
        iy=tv+np.clip((t*th).astype(int),0,th-1); ix=tu+np.clip((s*tw).astype(int),0,tw-1); tx=T[iy,ix]; bx=B[iy,ix]; ok=(s>=0)&(s<1)&(t>=0)&(t<1)&(tx[...,3]>0)&(z<zb[y0:y1,x0:x1]-1e-6)&(oy+s*ay+t*by<=24.05)
        luz=.72+.28*abs(n@np.array([.35,-.75,-.55])); c=np.where(bx[...,3:]>0,np.maximum(tx[...,:3],bx[...,:3]),tx[...,:3]*luz); img[y0:y1,x0:x1][ok]=c[ok]; mk[y0:y1,x0:x1][ok]=True; zb[y0:y1,x0:x1][ok]=z[ok]
    return img,mk
def solo(z0,z1,l=112):
    """chão de grama de enfeite, só para a cena; z0..z1 em pixels"""
    return monta(f'solo{z0}_{z1}',dict(tam=(256,256),p=[P('solo',(0,24,0),(0,0,0),[C(-l//2,0,z0,l,0,z1-z0,'grama_cena')])]))
def _grama(f,w,h,r): t=pega('grass_block_top')[...,:3]*cor('#93c96c')/255; m=t.mean((0,1))*.62+t*.38; yy,xx=np.mgrid[0:h,0:w]; return np.dstack([m[yy%16,xx%16],np.full((h,w),255.)])
DESENHO['grama_cena']=_grama
def _marca(f,w,h,r):
    """marca passageira: rachaduras finas que saem do meio (só um desenho por cima do chão)"""
    a=np.zeros((h,w,4)); q=random.Random(w)
    for i in range(9):
        g=i*math.tau/9+q.uniform(-.2,.2); x,y=w/2,h/2
        for k in range(int(w*q.uniform(.34,.5))):
            x+=math.cos(g); y+=math.sin(g); g+=q.uniform(-.35,.35); X,Y=int(x),int(y)
            if 0<=X<w and 0<=Y<h: a[Y,X]=(*cor('#2e2a1c'),255); 
            if k<w*.3 and 0<=X+1<w and 0<=Y<h: a[Y,X+1]=(*cor('#3f3424'),255)
    yy,xx=np.mgrid[0:h,0:w]; d=np.hypot(xx-w/2+.5,yy-h/2+.5); m=d+np.array([[q.uniform(-1.5,1.5) for _ in range(w)] for _ in range(h)])<w*.17; a[m,:3]=cor('#6b5238'); a[m,3]=255; return a
DESENHO['marca']=_marca
def marca(z,l=40,x=0): return monta(f'marca{l}',dict(tam=(64,64),p=[P('marca',(x,23.9,z),(0,0,0),[C(-l//2,0,-l//2,l,0,l,'marca')])]))
_cor=lambda *cs:(lambda f,w,h,r:np.array([[(*cor(cs[r.randrange(len(cs))]),255) for _ in range(w)] for _ in range(h)]).reshape(h,w,4))
DESENHO['terra_p']=_cor('#7a5a3c','#866043','#6a4e35'); DESENHO['pedra_p']=_cor('#7f7f7f','#747474','#8f8f8f'); DESENHO['po']=_cor('#cfc8bd','#bdb6aa','#ddd7cd'); DESENHO['luz_p']=_cor('#fff3c4','#ffffff')
def pontos(nome,ls):
    r=random.Random(nome); return monta(nome,dict(tam=(64,64),p=[P(f'{nome}{i}',(x,y,z),(r.uniform(0,90),r.uniform(0,90),0),[C(-s/2,-s/2,-s/2,s,s,s,m)]) for i,(x,y,z,s,m) in enumerate(ls)]))
def estouro(nome,z,n,raio,alt,mats,x=0,seed=1,ts=(2,3)):
    q=random.Random(seed); ls=[]
    for i in range(n): g=i*math.tau/n+q.uniform(-.2,.2); d=raio*q.uniform(.65,1); ls.append((x+d*math.cos(g),23-alt*q.random()**1.3,z+d*math.sin(g),q.choice(ts),mats[i%len(mats)]))
    return pontos(nome,ls)
# ---- pedra: 24 pixels de lado (1,5 bloco), textura de pedra do jogo, quinas quebradas em degraus
LADO=24
PEDRA=monta('pedra_g',dict(tam=(128,128),p=[P('pedra',(0,0,0),(0,0,0),[C(-12,-9,-9,24,18,18,'b:stone'),C(-10,-12,-10,19,23,19,'b:stone'),C(-9,-8,-12,18,17,24,'b:stone'),C(-7,9,-7,13,4,14,'b:coarse_dirt'),C(-11,-10,2,8,8,9,'b:cobblestone'),C(3,1,-11.5,8,8,8,'b:cobblestone')])]))
pedra=lambda p,r=(0,0,0):lugar(PEDRA,p,r)
def jogador(z,x=0,yaw=180,bracos=(-14,8),pernas=(6,-6),y=0):
    s='p:steve:'; bp=lambda n,X,Y,R,uv,c:P(n,(X,Y,0),R,[C(*c,s+uv)])
    return monta('jogador',dict(tam=(128,128),p=[P('j_lugar',(x,-y,z),(0,yaw,0),[],[P('jogador',(0,0,0),(0,0,0),[C(-4,0,-2,8,12,4,s+'16,16,8,12,4')],[P('j_cab',(0,0,0),(0,0,0),[C(-4,-8,-4,8,8,8,s+'0,0,8,8,8')]),bp('j_bd',-6,2,(bracos[0],0,8),'40,16,4,12,4',(-2,-2,-2,4,12,4)),bp('j_be',6,2,(bracos[1],0,-8),'40,16,4,12,4',(-2,-2,-2,4,12,4)),bp('j_pd',-2,12,(pernas[0],0,0),'0,16,4,12,4',(-2,0,-2,4,12,4)),bp('j_pe',2,12,(pernas[1],0,0),'0,16,4,12,4',(-2,0,-2,4,12,4))])])]))
# ---- poses. Mãos na pedra: (altura, frente, ângulo) do pulso; ângulo 0 aponta para o chão, 90 para a frente, 180 para cima
ENTRE=LADO/2+8.9                                   # do meio da pedra ao pulso: a palma encosta na face, sem entrar
AFUNDA=9                                           # quanto a pedra fica adiante do pulso
def maos(y,z,g,x=ENTRE):
    a=math.radians(g); v=np.array((0,math.cos(a),-math.sin(a))); return [(np.array((s*x,y,z)),eixo(v,(s,0,0))) for s in(-1,1)],np.array((0,y,z))+v*AFUNDA
ST=lambda **k:dict(dict(ty=7,tz=13,tr=40,cy=-27,cz=-7,cr=6,pd=14,pe=16,gd=0,ge=0),**k)
def par_livre(y,z,x=25): return [(np.array((s*x,y,z)),punho(s)) for s in(-1,1)]
_q=lambda l:(_no_(T0,'punho_'+l)['p'],_no_(T0,'punho_'+l)['R'])
POSES=dict(
 parado=(ST(),[_q('d'),_q('e')]),
 crava=(ST(tr=60,cr=14,cy=-28,cz=-7,pd=14,pe=17),maos(19,-27,8)[0]),
 arranca=(ST(tr=47,cr=8,pd=14,pe=17),maos(7,-30,30)[0]),
 ergue=(ST(ty=6,tz=10,tr=4,cy=-31,cz=-4,cr=2,pd=13,pe=9),maos(-64,2,180)[0]),
 passa=(ST(ty=6.5,tz=10,tr=20,cy=-30,cz=-4,cr=3,pd=15,pe=8),maos(-50,-28,130)[0]),   # no meio da subida e da descida: a pedra contorna a cabeça
 arremessa=(ST(ty=6.5,tz=9,tr=30,cy=-30,cz=-5,cr=4,pd=17,pe=4),maos(-19,-41,82)[0]),
 punhos_alto=(ST(ty=6,tz=10,tr=0,cy=-31,cz=-4,cr=-4,pd=13,pe=7),[(np.array((s*29,-60.,-6)),eixo((-.1*s,-.8,-.6),(0,.6,-.8))@R_(0,s*14,0)) for s in(-1,1)]),
 bate=(ST(tr=60,cr=10,cy=-28,cz=-7,pd=16,pe=14),par_livre(24-12.5,-37,17)),
)
def vira(q):
    e,h=q; pose.falta=0; return pose((e['ty'],e['tz'],e['tr']),(e['cy'],e['cz'],e['cr']),h[0],h[1],((e['pd'],e['gd']),(e['pe'],e['ge'])))
def meio(a,b,v):
    e={k:a[0][k]+(b[0][k]-a[0][k])*v for k in a[0]}; h=[]
    for (p,R),(q,S) in zip(a[1],b[1]):
        D=R.T@S; w=math.acos(max(-1,min(1,(np.trace(D)-1)/2)))
        if w<1e-4: Q=R
        else: x=np.array((D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1])); x=x/(np.linalg.norm(x)+1e-9); X=np.array([[0,-x[2],x[1]],[x[2],0,-x[0]],[-x[1],x[0],0]]); t=w*v; Q=R@(I+math.sin(t)*X+(1-math.cos(t))*X@X)
        h.append((p+(q-p)*v,Q))
    return e,h
def na_mao(q):
    """pedra presa entre as mãos: lugar e giro saem das próprias mãos"""
    (a,R),(b,_)=q[1]; v=R[:,1]; return (a+b)/2+v*AFUNDA,(-math.degrees(math.atan2(-v[2],v[1])),0,0)
QUEDA=-218                                         # onde a pedra bate (frente do bicho), uns 11 blocos adiante das mãos
def voo(t,a):
    """arco da pedra; t de 0 a 1, a = lugar em que saiu das mãos"""
    f=np.array((0,24-LADO*.42,QUEDA)); p=a+(f-a)*t; p[1]-=34*4*t*(1-t); return p
def confere():
    for n,q in POSES.items():
        g=vira(q); a,b=medidas(g[0]); print(n,'mão sem alcance: %.1f'%max(0,pose.falta),'blocos',np.round((b-a)/16,2))
def encosta():
    """folga entre cada mão e o meio da pedra nas poses em que ela está presa; a pedra tem 12 de meia largura"""
    for n in('arranca','ergue'):
        m=vira(POSES[n])[0]; h=acha(m['p'],'punho_e'); a,b=POSES[n][1][1]; v=[(a+b@np.array(c['p'])+b@(np.array(c['t'])*np.array(i)))[0] for c in h['c'] for i in np.ndindex(2,2,2)]; print(n,'mão começa a',round(min(v),2),'do meio; pedra vai até',LADO/2)
def acha(ps,n):
    for p in ps:
        r=p if p['n']==n else acha(p['f'],n)
        if r: return r
def cena(*x): return junta(*[i for i in x if i])
A=lambda ims,m=70:int(max(np.ptp(np.where(k)[0]) for _,k in ims))+m
MT=('terra_p','pedra_p','terra_p'); MP=('pedra_p','po','pedra_p')
if __name__=='__main__':
    q=sys.argv[1:] or ['pedrada','batida','gif']; confere(); encosta(); Z=-29
    def linha_(ims,ls): return ims,ls,A(ims)
    if 'pedrada' in q:
        cs=[cena(solo(-80,48),marca(Z,44),vira(POSES['crava']),estouro('t1',Z,14,24,12,MT)),
            cena(solo(-80,48),marca(-38,44),vira(POSES['arranca']),pedra(*na_mao(POSES['arranca'])),estouro('t2',-38,18,26,22,MT,seed=2)),
            cena(solo(-80,48),marca(-38,44),vira(POSES['ergue']),pedra(*na_mao(POSES['ergue'])),pontos('t3',[(x,y,z,s,'terra_p') for x,y,z,s in((-5,-48,-16,2),(6,-36,-17,3),(-8,-20,-22,2),(4,-4,-24,2),(9,12,-20,3))])),
            cena(solo(-96,48),vira(POSES['arremessa']),pedra(na_mao(POSES['arremessa'])[0]+np.array((0,-3,-12.)),(-100,0,0)),)]
        a0=na_mao(POSES['arremessa'])[0]
        ar=cena(solo(-260,48),vira(POSES['arremessa']),pedra(voo(.5,a0),(-190,10,0)),pontos('r5',[(*(voo(.5-.07*i,a0)+np.array((x,y,0))),s,'po') for i,x,y,s in((3,-5,2,3),(3,5,-4,3),(4,2,4,2),(4,-3,-2,2),(5,0,1,2))]),jogador(QUEDA,0,180,(-60,-20)))
        ba=cena(solo(-260,48),vira(POSES['parado']),marca(QUEDA,56),pedra((0,24-LADO*.42,QUEDA),(-300,20,0)),estouro('b6',QUEDA,26,34,30,MP,seed=5,ts=(2,3,4)),estouro('b7',QUEDA,16,24,8,('po',),seed=6,ts=(4,5)),jogador(QUEDA+48,46,130,(-120,-100),(35,-30),5))
        im=[visivel(c,58,5) for c in cs]
        salva(AQUI+'/golem-pedrada.png',[linha_(im[:2],['1','2']),linha_(im[2:],['3','4']),linha_([visivel(ar,58,4,2000)],['5']),linha_([visivel(ba,58,4,2000)],['6'])])
        salva(AQUI+'/golem-pedra-nas-maos.png',[linha_([visivel(cena(vira(POSES[n]),pedra(*na_mao(POSES[n]))),y,6,1600,p) for y,p in((0,8),(180,8),(90,8))],['frente','costas','lado'] if n=='ergue' else ['']*3) for n in('ergue','arranca')])
    if 'batida' in q:
        cs=[cena(solo(-96,48),vira(POSES['punhos_alto'])),cena(solo(-96,48),marca(-46,84),vira(POSES['bate']),estouro('o1',-46,24,44,10,('po','terra_p','po'),seed=3,ts=(3,4)),estouro('o2',-46,14,28,22,MT,seed=4))]
        salva(AQUI+'/golem-batida.png',[linha_([visivel(c,y,5) for c in cs],[l+'1',l+'2']) for y,l in((38,''),(0,''),(90,''))])
    if 'gif' in q:
        su=lambda v:v*v*(3-2*v); F=[]; PO=POSES; so=solo(-260,48); a0=na_mao(PO['arremessa'])[0]; J=lambda k:jogador(QUEDA-2,k*50,180-30*k,(-60*math.sin(k*9)-10,60*math.sin(k*9)-10),(40*math.sin(k*9),-40*math.sin(k*9)))
        def ad(qs,*x): F.append(cena(so,vira(qs),*x))
        for i in range(3): ad(PO['parado'],J(0))
        for i in range(5): ad(meio(PO['parado'],PO['crava'],su((i+1)/5)),J(0))
        for i in range(8): ad(PO['crava'],marca(Z,28+2*i),estouro(f'g{i%3}',Z,12,22,8+5*(i%3),MT,seed=i%3),J(0))
        for i in range(5): p=meio(PO['crava'],PO['arranca'],su((i+1)/5)); ad(p,marca(-34,44),pedra(*na_mao(p)),estouro(f'h{i%3}',-34,16,26,20,MT,seed=i),J(0))
        for i in range(8): v=2*su((i+1)/8); p=meio(PO['arranca'],PO['passa'],v) if v<1 else meio(PO['passa'],PO['ergue'],v-1); ad(p,marca(-34,44),pedra(*na_mao(p)),J(0))
        for i in range(5): ad(PO['ergue'],i<2 and marca(-34,44),pedra(*na_mao(PO['ergue'])),J(0))
        for i in range(4): v=2*((i+1)/4)**1.5; p=meio(PO['ergue'],PO['passa'],v) if v<1 else meio(PO['passa'],PO['arremessa'],v-1); ad(p,pedra(*na_mao(p)),J(.1*i))
        for i in range(7): t=(i+1)/7; ad(PO['arremessa'],pedra(voo(t,a0),(-82-220*t,20*t,0)),J(.3+.7*t))
        for i in range(8): v=su(min(1,(i+1)/6)); ad(meio(PO['arremessa'],PO['parado'],v),marca(QUEDA,56),i<2 and pedra(voo(1,a0),(-302,20,0)),i<6 and estouro(f'k{i}',QUEDA,26,14+7*i,30-4*i,MP,seed=5,ts=(2,3,4)),i<6 and estouro(f'l{i}',QUEDA,14,12+7*i,8,('po',),seed=6,ts=(3,4)),J(1))
        for i in range(4): ad(PO['parado'],J(1))
        tmp=tempfile.mkdtemp(); ims=[visivel(c,58,3,1700) for c in F]; K_=np.any([k for _,k in ims],0); y,x=np.where(K_); fs=[]
        for i,(im,_) in enumerate(ims): fs.append(f'{tmp}/{i:03}.png'); desenho.png(fs[-1],im[y.min()-8:y.max()+8,x.min()-8:x.max()+8])
        subprocess.run(['nice','convert','-delay','9','-loop','0',*fs,'-layers','optimize',AQUI+'/golem-pedrada.gif'],check=True); subprocess.run(['convert',*[fs[i] for i in range(2,len(fs),6)],'-append',tmp+'/tira.png'],check=True); shutil.copyfile(tmp+'/tira.png',os.environ.get('TIRA','/dev/null')); shutil.rmtree(tmp); print(len(F),'quadros')
