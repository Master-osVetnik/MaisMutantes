"""Morcego Mutante: as orelhas ficaram maiores que o corpo, porque ele enxerga pelo som; no chão, anda apoiado nas asas."""
from comum import *
K={}
def cores():
    b=lambda y,x: ponto('bat',y,x)
    K.update(p0=b(7,20+0) if 0 else b(1,15),p1=b(0,6),p2=b(0,7),p3=b(0,8),p4=b(4,8),p5=b(6,7),o=b(9,6),m0=b(1,44),m1=b(2,44),m2=b(6,44),m3=b(3,45),m4=b(2,45))
cores(); PELO=['p0','p1','p2','p3','p4','p5']
def pinta_mo(mat,face,w,h,rng):
    yy,xx=np.mgrid[0:h,0:w]; L=gerar.LUZ[face]**.6; c=mat[3:]; P=[K[k] for k in PELO]
    if c.startswith('pelo') or c.startswith('cab') or c=='focinho':
        # pelo em tufos que descem: claro em cima, escuro embaixo, como no morcego do jogo
        f=np.array([rng.uniform(-.09,.09) for _ in range(w)])[None,:]; t=(yy/max(h-1,1)) if face not in('cima','baixo') else np.zeros((h,w))+(.1 if face=='cima' else .75)
        a,b=dict(pelo=(.98,.80),cab=(1.0,.40),focinho=(1.0,.25)).get(c,(.85,.65)); q=a-t*b+f+np.array([[rng.uniform(-.05,.05) for _ in range(w)] for _ in range(h)])
        if face in('cima','baixo'): q=a-t*b+np.array([[rng.uniform(-.12,.06) for _ in range(w)] for _ in range(h)])
        return opaca(tons(P,np.clip(q,0,.999))*ruido(rng,w,h,.02),L*1.12)
    if c=='braco':                                     # osso da asa coberto de pele
        q=.62-.25*yy/max(h-1,1)+np.array([[rng.uniform(-.12,.12) for _ in range(w)] for _ in range(h)]); return opaca(tons(P,np.clip(q,0,.99)),L*1.1)
    if c=='dedo': return opaca((np.zeros((h,w,3))+K['m4'])*ruido(rng,w,h,.05),L)
    if c=='unha': return opaca((np.zeros((h,w,3))+cor('#cfc6b4'))*ruido(rng,w,h,.04),L)
    if c.startswith('orelha'):                         # concha: por dentro clara, com dobras de leve; beira escura
        m=tons(P,np.clip(.62-.02*yy+np.array([[rng.uniform(-.1,.1) for _ in range(w)] for _ in range(h)]),0,.99)); dentro=K['p5']*.62+cor('#b98a68')*.45
        if face=='frente': d=(xx>1)&(xx<w-2); m[d]=dentro; m[d&((xx==2)|(xx==w-3))]=dentro*.84; m[d&(yy%5==2)&(xx>2)&(xx<w-3)]=dentro*.92
        return opaca(m*ruido(rng,w,h,.03),L*1.1)
    if c.startswith('asa'):                            # membrana: beira de cima clara, dedos pintados, barra recortada
        m=np.zeros((h,w,3))+K['m2']; al=np.ones((h,w))*255; v=h-1-yy    # v=0 junto do braço
        if face not in('cima','baixo'): return np.zeros((h,w,4))
        n=c[-1]; x=(xx+.5)/w; k=dict(A=2,B=2,C=3)[n]; f=(x*k)%1
        fim=dict(A=h*(.98-.18*x),B=h*(.80+.18*x),C=h*(1-.70*x**1.5))[n]-np.sin(f*np.pi)*h*.17
        al[v>=fim]=0; m[(v<fim)&(v>=fim-1.6)]=K['m0']; m[(v<fim-1.6)&(v>=fim-2.6)]=K['m1']
        nerv=np.zeros((h,w),bool)
        for i in range(1,k+1): 
            X=np.round((i/k)*w-1-(0 if i==k else 0)); nerv|=(abs(xx-X)<.6)
        m[nerv&(v<fim-1)]=K['m4']; m[v<1]=K['m4']
        a=opaca(m*ruido(rng,w,h,.03),1.08); a[...,3]=al; return a
PINTOR['mo']=pinta_mo
def modelo(pose='chao'):
    G=dict(chao=(-18,0,0),voo=(-50,0,0),pendurado=(90,180,0))[pose]; Rc=gerar.rot(G)
    Rcab=gerar.rot(dict(chao=(-2,0,0),voo=(-6,0,0),pendurado=(12,0,180))[pose])
    # asa: braço, antebraço e ponta. Cada osso: para onde vai, e para onde a membrana dele pende (direções do mundo)
    A=dict(chao=[((.82,-.30,.22),(.1,.2,1)),((.20,.97,-.02),(.12,-.05,1)),((-.10,-.60,.80),(0,-.80,-.60))],
           voo=[((.88,-.46,.05),(0,.75,.66)),((.97,-.10,-.10),(0,.85,.5)),((.90,.36,.10),(-.3,.85,.45))],
           pendurado=[((-.95,-.05,.05),(0,-1,0)),((.12,-.98,-.22),(.75,0,-.66)),((-.10,.98,.10),(.88,0,-.48))])[pose]
    R1,R2,R3=[base3(x=x,z=z) for x,z in A]; fora=dict(chao=-3.5,voo=0,pendurado=3)[pose]
    mao=P('mao_e',(22,fora,0),rel(R2,R3),[C(0,-1,-1,28,2,2,'mo_dedo'),C(0,0,1,28,0,20,'mo_asaC_L')])
    ante=P('antebraco_e',(14,0,0),rel(R1,R2),[C(-3,-3,-3,24,6,6,'mo_braco'),C(0,0,2,22,0,20,'mo_asaB_L'),C(20,-4,-7,4,8,10,'mo_pelo2'),C(20,-1,-10,3,2,3,'mo_unha')],[mao])
    braco=P('braco_e',(7,-4,-7),rel(Rc,R1),[C(-3,-3.5,-3.5,19,7,7,'mo_pelo2'),C(0,0,2,14,0,20,'mo_asaA_L')],[ante])
    o=hexa(K['o']); ES=hexa(K['p0'])
    olho=lambda x,p:[('frente',x,6,3,3,o,'brilho'),('frente',p,7,1,2,ES)]
    # orelha: concha larga, reta por dentro e barriguda por fora, que afina na ponta
    ore=P('orelha_e',(3,-5,2),(-8,-12,31),[C(-5,-7,-1.5,16,7,3,'mo_orelha'),C(-5,-15,-1.5,18,8,3,'mo_orelha'),C(-4,-20,-1.5,16,5,3,'mo_orelha'),C(-2,-24,-1.5,12,4,3,'mo_orelha'),C(1,-28,-1.5,8,4,3,'mo_orelha'),C(4,-31,-1.5,4,3,3,'mo_orelha')])
    cab=P('cabeca',(0,3,-19) if pose=='pendurado' else (0,-5,-10),rel(Rc,Rcab),[C(-8,-8,-10,16,14,13,'mo_cab',*olho(1,3),*olho(12,12)),C(-3,-1,-12,6,4,2,'mo_focinho',('frente',2,0,2,2,ES)),C(-6,-10,-8,12,2,9,'mo_cab')],dois(ore))
    perna=P('perna_e',(5,4,9),rel(Rc,gerar.rot(dict(chao=(-6,-14,0),voo=(35,0,-8),pendurado=(0,0,180))[pose])),[C(-3,-2,-3,6,10,6,'mo_pelo2')]+[C(-3+i*2.5,8,-6,1,2,6,'mo_unha') for i in range(3)])
    corpo=P('corpo',(0,6,0),G,[C(-9,-9,-12,18,16,13,'mo_pelo'),C(-7,-7,1,14,13,11,'mo_pelo'),C(-7,-11,-10,14,2,10,'mo_pelo')],[cab]+dois(braco)+dois(perna))
    return dict(tam=(128,128),p=[corpo])
def com_teto(m):
    """põe um pedaço de pedra em cima, para a pose de cabeça para baixo"""
    m['p'].append(P('teto',(0,TETO,0),(0,0,0),[C(-24,-6,-8,16,8,16,'pedra'),C(-8,-6,-8,16,8,16,'pedra'),C(8,-6,-8,16,8,16,'pedra')])); return m
TETO=-22
