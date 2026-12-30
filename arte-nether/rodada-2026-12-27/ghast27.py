"""Ghast Mutante gigante (27/12/2026). 1 unidade = 1 pixel do Ghast do jogo. Sem lágrimas: a marca é o tamanho e os tentáculos.
Forma nossa, feita só com a textura do Ghast do Minecraft; nada foi tirado de outro mod."""
from base27 import *
from modelos27 import gB,gT
import functools
@functools.lru_cache(None)
def _k(g,l): return K(gT,g,l,g,0,0,0)
def cx_(g,l,y): k=_k(g,l); return dict(k,p=(k['p'][0],y,k['p'][2]))
def cara(q,ataca,x,y,l,vao,boca,manchas=(2,3,1)):
    """rosto do Ghast do jogo, ampliado: x,y do olho esquerdo; l largura do olho; vao entre os olhos; boca=(dy,larg)"""
    w=q.shape[1]; o=[]; dy,bl=boca; bx=(w-bl)//2
    for X in(x,x+l+vao):
        if ataca: o+=[(X,y-2,l,5,'#4c4848'),(X+1,y-2,l-2,1,'#2b2828'),(X+l//2-1,y,3,2,'#e01414'),(X+l//2-1,y+2,3,1,'#9c1010')]
        else: o+=[(X,y,l,2,'#5c5858'),(X,y,1,2,'#8d8888'),(X+l-1,y,1,2,'#8d8888'),(X+1,y+2,l-2,1,'#c6c2c2')]
        o+=[(X+1+i*3,y+(4 if ataca else 4),2,h,'#cfc4c4') for i,h in enumerate(manchas) if 1+i*3+2<=l]          # as manchas embaixo dos olhos que o Ghast do jogo já tem
    if ataca: o+=[(bx,y+dy-3,bl,bl+1,'#4c4848'),(bx+1,y+dy-2,bl-2,bl-1,'#2b2828'),(bx+2,y+dy+bl-5,bl-4,3,'#b01212')]
    else: o+=[(bx,y+dy,bl,2,'#5c5858'),(bx-1,y+dy+1,1,1,'#8d8888'),(bx+bl,y+dy+1,1,1,'#8d8888')]
    return pinta(q,*o)
def tenta(n,x,y,z,ang,segs,abre,curva,t=0,amp=4,fase=0,fim=(),junta=0,embute=0):
    """tentáculo pendente: ang = para que lado ele abre; abre = inclinação na raiz; curva = giro de cada gomo; balança com t (0 a 1)"""
    def f(i):
        if i>=len(segs): return list(fim)
        l,g=segs[i]; b=amp*(.4+.22*i); s=2*np.pi*(t-i*.11+fase); a=(-(abre if i==0 else curva[i-1] if i-1<len(curva) else 0)+b*np.sin(s),0,b*.6*np.cos(s))
        return [P('%s_%d'%(n,i),(0,0,0) if i==0 else (0,segs[i-1][0],0),a,[cx_(g,l+(g//2 if i<len(segs)-1 else 0)+(embute if i==0 else 0),-1-embute if i==0 else -g*.15)]+([cx_(g+junta,4,-2)] if junta and i else []),f(i+1))]
    return P(n,(x,y,z),(0,ang,0),[],f(0))
def ghastinho(n,p,r,ataca=False,l=10,t=0):
    m=l//2; r_=lambda q:pinta(q,*([(1,3,3,3,'#4c4848'),(2,4,1,1,'#e01414'),(l-4,3,3,3,'#4c4848'),(l-3,4,1,1,'#e01414'),(m-1,7,2,2,'#2b2828')] if ataca else [(1,4,3,1,'#5c5858'),(l-4,4,3,1,'#5c5858'),(m-1,7,2,1,'#5c5858')]))
    return P(n,p,r,[K(gB,l,l,l,0,-m,0,frente=r_)],[tenta('m%d'%i,x*2.8,m-.5,z*2.8,0,((4+(i%2)*2,2),(3,2)),0,(4,),t,6,i*.2) for i,(x,z) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1),(0,0)))])
def ghast(op,t=0,ataca=False):
    amp=4; q=[]; bob=1.5*np.sin(2*np.pi*t); inc=-6 if ataca else 0
    ab=8 if ataca else 0             # atacando, os tentáculos se abrem
    if op=='d':      # a escolhida: cabeça em cubo de 36, degrau em cima e os mesmos tentáculos da A nascendo na borda de baixo
        c=[K(gB,36,36,36,0,-26,0,frente=lambda f:cara(f,ataca,5,12,10,6,(10,8),())),K(gB,28,5,28,0,-31,0),K(gB,30,5,30,0,10,0)]
    if op in 'ad':
        raio=lambda a:(np.sin(a)*20,np.cos(a)*18) if op=='a' else tuple(q*min(15/max(abs(np.sin(a)),abs(np.cos(a))),18) for q in(np.sin(a),np.cos(a)))
    if op=='a':      # coroa: corpo largo e baixo, tentáculos saindo de toda a volta
        c=[K(gB,46,20,42,0,-10,0,frente=lambda f:cara(f,ataca,8,5,11,8,(6,8))),K(gB,38,5,34,0,-15,0),K(gB,40,5,36,0,10,0)]
    if op in 'ad':
        for i,G in enumerate((-32,-60,-88,-116,-146,180,146,116,88,60,32)):     # a frente fica aberta, para a boca aparecer
            a=np.radians(180+G); k=1 if i%2==0 else 0; q.append(tenta('t%d'%i,raio(a)[0],7 if op=='a' else 8,raio(a)[1],180+np.degrees(a),((13,8),(14,7),(14,6),(12,5),(10,4),(8,3)) if k else ((12,6),(12,5),(11,4),(9,3)),(52 if k else 34)+ab,(-26,-20,-12,4,8) if k else (-18,-14,4),t,amp,i*.17))
        q+=[tenta('d%d'%i,x*8,14,z*7,0,((11,5),(10,4),(9,3)),0,(3,3),t,amp,i*.3) for i,(x,z) in enumerate(((-1,-1),(1,-1),(0,0),(-1,1),(1,1)))]
    if op=='b':      # torre: corpo alto, cinco tentáculos enormes com juntas grossas
        c=[K(gB,30,40,30,0,-24,0,frente=lambda f:cara(f,ataca,4,13,9,4,(9,7))),K(gB,24,4,24,0,-28,0),K(gB,26,4,26,0,16,0)]
        for i,a in enumerate((36,108,180,252,324)): r=np.radians(a); q.append(tenta('t%d'%i,np.sin(r)*9.5,17,np.cos(r)*9.5,180+a,((18,10),(18,9),(17,8),(15,6),(12,4)),(30 if i%2 else 20)+ab,(-16,-30,10,30) if i%2 else (4,-38,-8,34),t,amp,i*.21,junta=2))
    if op=='c':      # ninhada: três ghasts pequenos levados enrolados nos tentáculos
        c=[K(gB,36,32,34,0,-18,0,frente=lambda f:cara(f,ataca,5,10,10,6,(9,8))),K(gB,30,4,28,0,-22,0),K(gB,30,4,28,0,14,0)]
        T=((14,8),(14,7),(13,6),(12,5),(9,4)); leva={1:16,4:2,6:9}
        for i in range(8):
            a=2*np.pi*(i+.5)/8; g=i in leva; q.append(tenta('t%d'%i,np.sin(a)*13,14,np.cos(a)*12,180+np.degrees(a),T[:3] if g else T,(30 if g else 12)+ab,(-16,-14) if g else (-6,-8,4,8),t,amp*.7 if g else amp,i*.19,fim=[ghastinho('g%d'%i,(0,17,0),(0,-180-np.degrees(a),0),ataca,t=t)] if g else ()))
    return [P('c',(0,bob,0),(inc,0,0),c,q)]
# a cabeça visível é só o cubo: sem peça embaixo. (largura, altura, degrau: largura e altura)
CUBOS={'1':(36,36,28,3),'2':(40,36,32,3),'3':(36,36,28,1)}
def ghast_cubo(v,t=0,ataca=False,tentaculos=True):
    w,h,dw,dh=CUBOS[v]; y0=10-h; q=[]; ab=8 if ataca else 0; k_=w/36
    c=[K(gB,w,h,w,0,y0,0,frente=lambda f:cara(f,ataca,(w-26)//2,12,10,6,(12,8),())),K(gB,dw,dh,dw,0,y0-dh,0)]
    if tentaculos:
        for i,G in enumerate((-32,-60,-88,-116,-146,180,146,116,88,60,32)):     # os mesmos da A, mais enterrados: saem pela borda de baixo sem subir pelos lados
            a=np.radians(180+G); k=i%2==0; r=min(15.5/max(abs(np.sin(a)),abs(np.cos(a))),18.5)*k_
            q.append(tenta('t%d'%i,np.sin(a)*r,8 if k else 8.5,np.cos(a)*r,180+np.degrees(a),((13,8),(14,7),(14,6),(12,5),(10,4),(8,3)) if k else ((12,6),(12,5),(11,4),(9,3)),(52 if k else 34)+ab,(-26,-20,-12,4,8) if k else (-18,-14,4),t,4,i*.17,embute=4))
        q+=[tenta('d%d'%i,x*8,10,z*7,0,((11,5),(10,4),(9,3)),0,(3,3),t,4,i*.3) for i,(x,z) in enumerate(((-1,-1),(1,-1),(0,0),(-1,1),(1,1)))]
    return [P('c',(0,1.5*np.sin(2*np.pi*t),0),(-6 if ataca else 0,0,0),c,q)]
ID=dict(a='Coroa: corpo largo e baixo, com tentáculos saindo de toda a volta',b='Torre: corpo alto e cinco tentáculos enormes, com juntas',c='Ninhada: leva três ghasts pequenos pendurados nos tentáculos')
