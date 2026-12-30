"""Axolote Mutante: as brânquias viraram uma juba enorme e macia; corpo baixo e gordo; o mesmo rosto do jogo."""
from comum import *
CORES=dict(rosa='lucy',marrom='wild',dourado='gold',ciano='cyan',azul='blue')
PT=dict(claro=(6,3),m1=(7,2),m2=(8,2),esc=(10,1),fundo=(10,0),olho=(8,4),boca=(8,8),dedo=(16,2),palma=(16,3),b1=(38,3),b2=(37,3),b3=(38,4),n1=(26,4),n2=(26,2))
K={}
def usa(cor):
    t='axolotl/axolotl_'+CORES[cor]; K.clear(); K.update({k:ponto(t,*v) for k,v in PT.items()}); return t
def pinta_ax(mat,face,w,h,rng):
    yy,xx=np.mgrid[0:h,0:w]; L=gerar.LUZ[face]**.6; c=mat[2:]
    if c=='pele' or c=='cabeca':
        m=np.zeros((h,w,3))+K['claro']
        if face=='cima':                               # faixa das costas, como no jogo
            if c=='pele': b=np.array([rng.choice((0,0,1)) for _ in range(h)])[:,None]; d=abs(xx+.5-w/2); m[d<w*.17+b]=K['m1']; m[d<w*.09+b]=K['m2']
        elif face=='baixo': m[:]=K['m1']; m[(xx>1)&(xx<w-2)&(yy>1)&(yy<h-2)]=K['m2']
        else:                                          # barrado de baixo, em ondas de 2 pixels
            o=np.repeat([rng.choice((0,1,2)) for _ in range(w//2+1)],2)[:w][None,:]; k=h-1-yy; g=max(1,h/13)
            if h>5: m[k<4.2*g+o-1]=K['m1']; m[k<2.4*g+o-1]=K['m2']; m[k<1]=K['esc']
        return opaca(m*ruido(rng,w,h,.018),L)
    if c.startswith('tufo'):                                      # filamentos macios: fios de cima a baixo, ponta clara
        m=np.zeros((h,w,3)); f=[rng.uniform(-.16,.16) for _ in range(w)]
        for x in range(w):
            for y in range(h): t=(y/max(h,8) if face not in('cima','baixo') else .55)+f[x]+(.18 if x%3==2 else 0)+(.3 if c=='tufoesc' else 0); m[y,x]=K['b1'] if t<.42 else K['b2'] if t<.78 else K['b3']
        return opaca(m*ruido(rng,w,h,.025),L if face not in('cima','baixo') else .8)
    if c.startswith('leque'):                          # folha arredondada: franja de fios saindo de um eixo, ponta clara
        m=np.zeros((h,w,3)); cx=abs(xx+.5-w/2)/(w/2); al=np.zeros((h,w)); esc=c=='lequeesc'
        for x in range(w):
            for y in range(h):
                X,Y=min(x,w-1-x),y; f=((X-Y)//2)%3     # fios inclinados, iguais dos dois lados
                r=((cx[y,x])**2.6+(max(0,(h*.42-y-.5)/(h*.42)))**2.4) if y<h*.42 else (cx[y,x]/(1-.55*((y-h*.42)/(h*.58))**1.6))**2.6
                if r<(1.0 if f!=2 else .74): al[y,x]=255
                q=cx[y,x]*.35+(1-y/h)*.55+(.10 if f==0 else -.12 if f==2 else 0)+(.22 if r>.62 else 0); q-=.34 if esc else 0
                m[y,x]=K['b1']*.55+K['m1']*.45 if q>.86 else K['b1'] if q>.5 else K['b2'] if q>.22 else K['b3'] if q>-.08 else K['dedo']*.35+K['b3']*.65
        a=opaca(m*ruido(rng,w,h,.02),1.0); a[...,3]=al; return a
    if c=='haste': return opaca((np.zeros((h,w,3))+K['b3'])*ruido(rng,w,h,.03),L*.93)
    if c=='nadL' or c=='nad':
        m=np.zeros((h,w,3))+K['n1']; m[(xx%4==1) if face in('dir','esq') else (yy%4==1)]=K['n2']; return opaca(m*ruido(rng,w,h,.02),L)
    if c=='dedo': return opaca((np.zeros((h,w,3))+K['dedo'])*ruido(rng,w,h,.03),L)
    if c=='perna':
        m=np.zeros((h,w,3))+K['m1']; 
        if face not in('cima','baixo'): m[h-1-yy<2]=K['m2']
        return opaca(m*ruido(rng,w,h,.02),L)
PINTOR['ax']=lambda mat,*a: pinta_ax('ax'+mat[3:],*a)
def pluma(n,p,d,larg,comp,g=5,pai=np.eye(3),frente=(0,0,-1),mat='ax_leque',curva=12):
    """uma brânquia: miolo gordo e, em volta, uma folha de franja macia (com recorte por pixel); d = para onde cresce"""
    R=base3(y=-np.array(d,float),z=-np.array(frente,float)); m=larg//2-1; t='ax_tufo' if mat=='ax_leque' else 'ax_tufoesc'
    return P(n,p,rel(pai,R),[C(-m/2,-comp+4,-g/2,m,comp-3,g,t),C(-larg/2,-comp,0,larg,comp,0,mat)])
def modelo(pose='chao'):
    ol=lambda f,x:[(f,x,7,3,3,hexa(K['olho']))]; br=hexa(K['olho']*.4+np.array([255,235,255])*.6)
    cab=P('cabeca',(0,1,-10),(-4,0,0),[C(-11,-9,-13,22,15,14,'ax_cabeca',*ol('frente',0),*ol('frente',19),*ol('esq',0),*ol('dir',11),('frente',2,7,1,1,br),('frente',19,7,1,1,br),('frente',8,8,6,2,hexa(K['boca']))),C(-9,-11,-11,18,2,11,'ax_cabeca')])
    fs=[]
    for i,(ang,l,comp,px,py) in enumerate(((22,15,21,6,-8),(58,15,22,9,-6),(94,15,20,9,2))):          # as três de cada lado, como no jogo
        a=np.radians(ang); fs+=dois(pluma('branquia_e%d'%i,(px,py,-2.5),(np.sin(a),-np.cos(a),.30),l,comp,6))
    for i,(ang,comp,r) in enumerate(((0,24,6),(40,23,8),(77,22,8))):                                    # segunda camada, atrás, nos vãos
        a=np.radians(ang); t=pluma('juba_%s%d'%('e' if i else 'c',i),(r*np.sin(a),-5*np.cos(a),1.5),(np.sin(a),-np.cos(a),.62 if i else .42),15,comp,5,mat='ax_lequeesc'); fs+=dois(t) if i else [t]
    cab['f']=fs
    cauda=P('cauda',(0,-1,14),(5,0,0),[C(-6,-5,-1,12,11,10,'ax_pele'),C(-1,-10,-6,2,6,16,'ax_nad')],[P('cauda2',(0,0,8),(-3,12,0),[C(-4,-4,0,8,9,12,'ax_pele'),C(-1,-11,0,2,8,13,'ax_nad'),C(-1,4,-2,2,4,15,'ax_nad')],[P('cauda3',(0,0,12),(-3,12,0),[C(-1,-9,0,2,16,6,'ax_nad'),C(-1,-6,6,2,11,3,'ax_nad')])])])
    corpo=P('corpo',(0,11,0),(0,0,0),[C(-11,-8,-11,22,16,19,'ax_pele'),C(-13,-3,-8,26,10,14,'ax_pele'),C(-10,-7,8,20,14,8,'ax_pele')],[cab,cauda])
    def pata(n,x,z,ry): return P(n,(x,15,z),(0,ry,0),[C(-3,-2,-4,8,11,8,'ax_perna')]+[C(-3+i*3,7,-7,2,2,4,'ax_dedo') for i in range(3)])
    return dict(tam=(128,128),p=[corpo]+dois(pata('perna_e0',12,-6,-30))+dois(pata('perna_e1',10,9,-45)))
