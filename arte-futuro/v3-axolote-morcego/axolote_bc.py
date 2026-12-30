"""Axolote, versões B (juba de nuvem, com volume) e C (juba comprida, caída para trás). Mesmo rosto e mesma pele da A."""
from axolote import *
def cabeca(p,r,l=22,a=15,filhos=()):
    ol=lambda f,x:[(f,x,7,3,3,hexa(K['olho']))]; br=hexa(K['olho']*.4+np.array([255,235,255])*.6); L=l//2
    return P('cabeca',p,r,[C(-L,-9,-13,l,a,14,'ax_cabeca',*ol('frente',0),*ol('frente',l-3),*ol('esq',0),*ol('dir',11),('frente',2,7,1,1,br),('frente',l-3,7,1,1,br),('frente',L-3,8,6,2,hexa(K['boca']))),C(-L+2,-11,-11,l-4,2,11,'ax_cabeca')],filhos)
def pata(n,x,y,z,ry,a=11): return P(n,(x,y,z),(0,ry,0),[C(-3,-2,-4,8,a,8,'ax_perna')]+[C(-3+i*3,a-4,-7,2,2,4,'ax_dedo') for i in range(3)])
def nuvem(x,y,z,l,a,p,mat='ax_nuvem',t=2): return [C(x-l/2,y-a/2,z,l,a,p,mat),C(x-l/2+t,y-a/2-2,z+2,l-2*t,2,p-4,mat)]
def modelo_b():
    # três bolas fofas de cada lado, como as três brânquias, encostadas em volta da cabeça; outra fileira, atrás, fecha os vãos
    def bola(n,x,y,z,l,a,p,rz): return P(n,(x,y,z),(0,0,rz),[C(-l/2,-a/2,-p/2,l,a,p,'ax_nuvem'),C(-l/2+2,-a/2-2,-p/2+2,l-4,a+4,p-4,'ax_nuvem'),C(-l/2-2,-a/2+2,-p/2+2,l+4,a-4,p-4,'ax_nuvem')])
    fs=dois(bola('branquia_e0',8,-15,-1,13,11,13,16))+dois(bola('branquia_e1',18,-7,-1,12,12,13,28))+dois(bola('branquia_e2',18,4,-1,11,9,12,4))
    fs+=dois(P('juba_e0',(7,-13,10),(0,0,12),[C(-7,-6,-5,14,14,10,'ax_nuvemesc')]))+dois(P('juba_e1',(15,-2,10),(0,0,14),[C(-6,-8,-5,12,16,10,'ax_nuvemesc')]))
    cab=cabeca((0,2,-9),(-4,0,0),24,15,fs)
    cauda=P('cauda',(0,0,12),(8,0,0),[C(-6,-5,-1,12,11,9,'ax_pele'),C(-1,-9,-2,2,6,12,'ax_nad')],[P('cauda2',(0,1,7),(-4,16,0),[C(-3,-4,0,6,8,9,'ax_pele'),C(-1,-10,0,2,17,12,'ax_nad'),C(-1,-7,12,2,11,3,'ax_nad')])])
    corpo=P('corpo',(0,11,0),(0,0,0),[C(-12,-9,-10,24,18,20,'ax_pele'),C(-14,-4,-7,28,12,15,'ax_pele'),C(-9,-6,10,18,13,5,'ax_pele')],[cab,cauda])
    return dict(tam=(128,128),p=[corpo]+dois(pata('perna_e0',13,16,-5,-25,10))+dois(pata('perna_e1',12,16,8,-40,10)))
def pena(n,p,d,lado,larg,comp,g=6):
    """brânquia deitada para trás: miolo gordo que afina e uma folha de franja virada para o lado"""
    o=pluma(n,p,d,larg,comp,g,frente=lado); m=larg//2-1; o['c'][0]=C(-m/2,-comp*.62,-g/2,m,int(comp*.62)+1,g,'ax_mecha'); o['c'].append(C(-m/2+1,-comp+4,-g/2+1,m-2,int(comp*.38)-3,g-2,'ax_mecha')); return o
def modelo_c():
    fs=dois(pena('branquia_e0',(6,-8,-3),(.48,-.55,.80),(1,-.35,-.6),17,30))+dois(pena('branquia_e1',(10,-4,-3),(.70,-.10,.80),(.8,-.45,-.6),17,30))+dois(pena('branquia_e2',(10,1,-3),(.70,-.03,.80),(.8,-.2,-.7),13,22))
    cab=cabeca((0,0,-15),(-5,0,0),22,14,fs)
    cauda=P('cauda',(0,0,17),(4,0,0),[C(-5,-4,-1,10,9,12,'ax_pele'),C(-1,-8,2,2,5,11,'ax_nad')],[P('cauda2',(0,0,10),(-2,10,0),[C(-3,-3,0,6,7,14,'ax_pele'),C(-1,-9,1,2,7,15,'ax_nad'),C(-1,4,1,2,4,15,'ax_nad')],[P('cauda3',(0,0,14),(-3,12,0),[C(-1,-8,1,2,15,6,'ax_nad'),C(-1,-5,7,2,10,4,'ax_nad')])])])
    corpo=P('corpo',(0,14,0),(0,0,0),[C(-10,-7,-16,20,14,18,'ax_pele'),C(-12,-2,-12,24,8,24,'ax_pele'),C(-8,-6,2,16,13,16,'ax_pele')],[cab,cauda])
    return dict(tam=(128,128),p=[corpo]+dois(pata('perna_e0',12,17,-10,-45,9))+dois(pata('perna_e1',10,17,11,-60,9)))
def pinta_bc(mat,face,w,h,rng):
    yy,xx=np.mgrid[0:h,0:w]; L=gerar.LUZ[face]**.6
    if 'nuvem' in mat:                                 # penugem enrolada: cachinhos de 3 pixels, claros em cima
        m=np.zeros((h,w,3))+K['b1']*.5+K['b2']*.5; esc='esc' in mat
        if esc: m[:]=K['b3']
        elif face not in('cima','baixo'): m[yy>h*.55]=K['b2']; m[yy>h*.8]=K['b3']
        for _ in range(w*h//17):
            x,y=rng.randrange(w),rng.randrange(h); c=K['b1']*.55+K['m1']*.45 if rng.random()<.35 else K['b1']
            if esc: c=K['b2']
            m[y,max(0,x-1):x+2]=c; m[min(h-1,y+1),min(w-1,x+1)]=c
            if y+2<h and x+1<w: m[y+2,max(0,x-1):x+1]=K['b3'] if not esc else K['b3']*.75+K['dedo']*.25
        return opaca(m*ruido(rng,w,h,.02),L if face not in('cima','baixo') else .97 if face=='cima' else .8)
    m=np.zeros((h,w,3)); f=[rng.uniform(-.14,.14)+(.2 if x%3==2 else 0) for x in range(w)]    # mecha: fios ao comprido
    for x in range(w):
        for y in range(h): t=y/max(h,8)*.7+f[x]; m[y,x]=K['b1']*.55+K['m1']*.45 if t<.02 else K['b1'] if t<.34 else K['b2'] if t<.62 else K['b3']
    return opaca(m*ruido(rng,w,h,.02),L if face not in('cima','baixo') else .9)
_a=PINTOR['ax']; PINTOR['ax']=lambda mat,*a: pinta_bc(mat,*a) if 'nuvem' in mat or 'mecha' in mat else _a(mat,*a)
