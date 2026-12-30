"""As duas provas do guia: Creeper e Enderman, do zero, em caixas do Minecraft."""
import math,random
from base import *
from modelos import espelha
# ================================================================ Creeper: a pressão da explosão inchou o corpo e a pele abriu
PELE.update(cr=('#62bb55','#3c9641','#96d688','#cfe8c6',.66),cr_e=('#469a40','#2f7534','#6ab55e','#96d688',.55),cr_pe=('#22402a','#16291c','#33583a','#33583a',.6))
ACESO['cr_luz']=('#f6ffd0','#9be84a',255)
def rasgo(face,cx,y0,larg):
    """furo na pele, em degraus: larg = largura de cada linha; beirada escura de um lado e clara do outro"""
    r=[]
    for i,(d,l) in enumerate(larg):
        x=cx+d-l//2; r+=[(face,x-1,y0+i,1,1,'#1f5a2a'),(face,x+l,y0+i,1,1,'#1f5a2a'),(face,x,y0+i,l,1,FURO)]
    return r
def creeper():
    PT='#0d150e'; LZ='#d9ff8f'
    def perna(n,x,z,ry):
        a=26; l=14; jy=11-l*math.sin(math.radians(a)); c=20-jy
        return P('perna_e'+n,(x,11,z),(0,ry,0),[],[P('coxa_e'+n,(0,0,0),(0,0,-a),[C(-4,-4,-4,l+7,8,8,'cr')],[P('canela_e'+n,(l,0,0),(0,0,a),[C(-4,1,-4,8,round(c)-1,8,'cr_e'),C(-5,round(c),-5,10,4,10,'cr_pe')])])])
    cab=P('cabeca',(0,-11,-3),(9,0,0),[C(-8,-15,-9,16,16,14,'cr',
        *[('frente',x,4,4,4,PT) for x in(2,10)],*[('frente',x,5,2,2,LZ,'brilho') for x in(4,10)],('frente',6,8,4,2,PT),('frente',4,10,8,4,PT),('frente',4,14,2,1,PT),('frente',10,14,2,1,PT))])
    corpo=P('corpo',(0,8,0),(0,0,0),[C(-8,0,-8,16,8,16,'cr_e'),
        C(-11,-11,-9,22,13,21,'cr',*rasgo('tras',11,0,[(0,4),(1,5),(1,6),(1,7),(0,6),(0,6),(-1,5),(-1,4),(-2,3),(-2,2)]),*rasgo('esq',11,1,[(2,1),(2,2),(1,3),(1,4),(0,4),(-1,3),(-1,2),(-2,2),(-2,1)]),*rasgo('dir',10,1,[(-2,1),(-1,2),(-1,3),(0,4),(0,4),(1,3),(2,2),(2,2),(3,1)])),
        C(-7,-17,-5,14,6,14,'cr',*rasgo('tras',7,1,[(0,1),(0,2),(1,3),(0,3),(0,4)])),C(-6,-16,-4,12,16,12,'cr_luz'),C(-10,-10,-7,20,9,18,'cr_luz')],[cab])
    return dict(tam=(128,128),p=[corpo]+par(perna('0',6,-4,42))+par(perna('1',6,6,-42)))
# ================================================================ Enderman: o peito sumiu e o núcleo segura o corpo
PELE.update(en=('#211d28','#131118','#302a3a','#40354f',.75))
ACESO.update(nu_c=('#ffe6ff','#f27bff',255),nu_m=('#e25cff','#a32be0',150),nu_f=('#b23cf0','#6a1fc0',80),po_a=('#e25cff','#c13df0',255),po_b=('#8a35e0','#6a1fc0',255))
def comido(w,h,topo,seed):
    """a beirada junto do núcleo: pele em degraus, comida pela luz roxa. topo=True: a beirada de cima"""
    g=random.Random(seed); r=[]
    for face,l in(('frente',w),('tras',w),('esq',8),('dir',8)):
        x=0
        while x<l:
            q=min(g.choice((1,2,2,3)),l-x); f=g.choice((0,1,2,2,3)); y=lambda i:i if topo else h-1-i
            for i in range(f): r.append((face,x,y(i),q,1,FURO))
            r.append((face,x,y(f),q,1,'#8a35c4')); r.append((face,x,y(f+1),q,1,'#432059')); x+=q
    return r
GIRA={'grama':(6,14,-5),'pedra':(-5,-20,6)}
def nivel(*rs,gira):
    """ângulo que deixa o bloco quase reto no ar, desfazendo o giro do braço"""
    R=np.eye(3)
    for r in rs: R=R@gerar.rot(r)
    q=R.T@gerar.rot(gira); return tuple(round(math.degrees(v),1) for v in(math.atan2(q[2,1],q[2,2]),-math.asin(q[2,0]),math.atan2(q[1,0],q[0,0])))
def enderman(po=True,blocos=True):
    OL='#ff6bff'; OC='#ffd9ff'
    perna=P('perna_e',(5.5,-7,0),(-7,0,-6),[C(-2,-1,-2,4,17,4,'en')],[P('canela_e',(0,16,0),(13,0,3),[C(-2,-1,-2,4,16,4,'en')])])
    def br(n): return P('braco_e',(9,-7,0),(-32,0,-50),[C(-2,-3,-2,4,24,4,'en')],[P('antebraco_e',(0,20,0),(0,0,-98),[C(-2,-1.5,-2,4,25,4,'en')],[P('mira_e',(0,38,0),nivel((20,0,0),(-32,0,-50),(0,0,-98),gira=GIRA[n]),[C(-8,-8,-8,16,16,16,n)] if blocos else [])])])
    cab=P('cabeca',(0,-9,-5),(-12,0,0),[C(-8,-11,-10,16,11,14,'en',*[('frente',x,6,5,2,OL,'brilho') for x in(1,10)],*[('frente',x,6,2,2,OC,'brilho') for x in(3,11)]),C(-7,0,-9,14,3,12,'en')])
    tronco=P('tronco',(0,-31,2),(20,0,0),[C(-8,-9,-4,16,10,8,'en',*comido(16,10,False,3))],[cab,br('grama'),espelha(br('pedra'))])
    nucleo=P('nucleo',(0,-20.5,0),(0,0,0),[],[P('nu%d'%i,(0,0,0),r,[C(-t/2,-t/2,-t/2,t,t,t,m)]) for i,(t,m,r) in enumerate([(10,'nu_c',(20,30,0)),(15,'nu_m',(45,20,35)),(18,'nu_f',(15,50,45))])])
    if po:
        g=random.Random(5)
        for i in range(40):
            r=g.uniform(11,21); a=g.uniform(0,6.28); b=g.uniform(-.9,.9); t=g.choice((1,1,2)); nucleo['f'].append(P('po%d'%i,(r*math.cos(a)*math.cos(b),r*math.sin(b),r*math.sin(a)*math.cos(b)),(0,0,0),[C(0,0,0,t,t,t,g.choice(('po_a','po_b')))]))
    return dict(tam=(128,128),p=[tronco,P('quadril',(0,0,0),(0,0,0),[C(-8,-13,-4,16,8,8,'en',*comido(16,8,True,4))]),nucleo]+par(perna))
