#!/usr/bin/env python3
"""Proposta de arte dos mutantes do Nether. Uso: nether.py <pasta das fotos>"""
import sys,os,math
import numpy as np
import gerar
from gerar import MAT,monta,foto,png,quads
from modelos import C,P,par,patas,olho,M as M1
gerar.RES=os.path.join(os.path.dirname(os.path.abspath(__file__)),'saida')
MAT.update({'ghast':('#e8e6ea',.04,'manchinhas','#b9b3c2'),'magma':('#3a1512',.14,'placas','#1c0907'),'nucleo':('#ff8a1e',.14,'fogo','#ffe066'),'strider':('#a33a3a',.08,'manchinhas','#6d2430'),'strider_pe':('#5b4a52',.08,'liso',None),
'fio':('#4a2a33',.12,'pelo','#2c171d'),'piglin':('#e0a07a',.05,'musculo','#b97a58'),'couro':('#5a3a26',.09,'dobras','#38220f'),'ouro':('#f2c33a',.07,'veios','#b98516'),'negro':('#2e2628',.08,'dobras','#191315'),
'podre':('#6f9455',.09,'manchas','#d58d83'),'ossada':('#ddd6bf',.07,'veios','#a69c80'),'hoglin':('#b5684f',.08,'pelo','#8d4a37'),'juba':('#7a4a2c',.12,'pelo','#4d2b17'),'zoglin':('#cf8f86',.07,'manchas','#6f9455'),
'blaze':('#e8a41e',.08,'veios','#ffe27a'),'vara':('#ffb52e',.12,'fogo','#fff1a0'),'fumaca':('#3b3330',.15,'manchinhas','#6a5a50'),'wosso':('#33343a',.10,'veios','#1b1b20'),'pedra':('#77777b',.09,'manchinhas','#4d4d52'),
'wither':('#26262c',.10,'manchinhas','#4a4a55'),'wither_o':('#3a3a44',.09,'veios','#1b1b22')})
F='#ffd21a'; M={}
# ghast: três rostos
def rosto(f): return [olho(f,4,9,'#ff3a24',7,2),olho(f,17,9,'#ff3a24',7,2),(f,5,11,2,9,'#a79fb5'),(f,8,11,1,5,'#a79fb5'),(f,21,11,2,9,'#a79fb5'),(f,19,11,1,5,'#a79fb5'),(f,10,17,8,7,'#3a1d22'),(f,12,19,4,4,'#ff8a1e','brilho')]
def tg(i,x,z,l): return P('tent%d'%i,(x,11,z),(0,0,0),[C(-2.5,0,-2.5,5,l,5,'ghast')],[P('ponta%d'%i,(0,l,0),(10 if z>0 else -10,0,0),[C(-1.5,0,-1.5,3,l-2,3,'ghast')])])
M['ghast']=dict(rot='Ghast',tam=(128,128),p=[P('corpo',(0,-10,0),(0,0,0),[C(-14,-16,-14,28,28,28,'ghast',*rosto('frente'),*rosto('esq'),*rosto('dir')),C(-9,-20,-9,18,4,18,'ghast'),C(4,-23,-2,7,4,7,'ghast'),C(-14,-19,5,8,5,8,'ghast')],
  [tg(i,x,z,l) for i,(x,z,l) in enumerate([(-10,-10,11),(0,-10,8),(10,-10,12),(-10,0,9),(0,0,13),(10,0,8),(-10,10,12),(0,10,9),(10,10,11)])])])
# cubo de magma
def ma(): return P('braco_e',(13,-15,0),(0,0,-18),[C(0,-3,-4,7,8,8,'magma'),C(1,5,-3,5,2,6,'nucleo'),C(-.5,7,-4.5,8,8,9,'magma')])
M['magma']=dict(rot='Cubo de Magma',tam=(128,128),p=[P('corpo',(0,24,0),(0,0,0),[C(-11,-26,-11,22,25,22,'nucleo'),C(-13,-6,-13,26,6,26,'magma'),C(-14,-14,-14,28,6,28,'magma'),C(-13,-22,-13,26,6,26,'magma',olho('frente',3,1,'#ffe066',7,4),olho('frente',16,1,'#ffe066',7,4),('frente',7,2,2,3,'#a01808'),('frente',17,2,2,3,'#a01808')),C(-12,-27,-12,24,4,24,'magma'),
   *[C(x,-16,-14.5,3,3,2,'magma') for x in(-9,-3,3,8)],C(-7,-32,-6,5,5,5,'magma'),C(2,-31,1,6,4,6,'magma')],par(ma()))])
# strider
def fio(n,x,y,rz): return P('fio_e%s'%n,(x,y,0),(0,0,rz),[C(0,-.5,-7,11,1,14,'fio')])
M['strider']=dict(rot='Strider',tam=(128,128),p=[P('corpo',(0,-8,0),(0,0,0),[C(-10,-10,-10,20,18,20,'strider',olho('frente',2,5,'#fff0d8',3,3),olho('frente',15,5,'#fff0d8',3,3),('frente',3,6,1,2,'#231015'),('frente',16,6,1,2,'#231015'),('frente',5,12,10,1,'#4d1822'),('frente',4,13,1,2,'#4d1822'),('frente',15,13,1,2,'#4d1822')),
   C(-6,-21,-6,12,11,12,'strider',olho('frente',1,3,'#fff0d8',2,2),olho('frente',9,3,'#fff0d8',2,2),('frente',3,7,6,1,'#4d1822'),('frente',2,8,1,1,'#4d1822'),('frente',9,8,1,1,'#4d1822'))],
   par(fio('',10,-7,24))+par(fio('2',10,-1,34))+par(fio('3',6,-17,14))+[P('crina',(0,-21,0),(0,0,0),[C(-.5,-6,-5,1,6,10,'fio')])])]
  +patas([(6,0,-6,[C(-2.5,-1,-2.5,5,22,5,'strider'),C(-3.5,21,-5,7,3,8,'strider_pe')]),(6,0,6,[C(-2.5,-1,-2.5,5,22,5,'strider'),C(-3.5,21,-4,7,3,8,'strider_pe')])]))
# armas, seguras pela mão (y para baixo no braço)
def espada(y,mat): return [C(1,y,-6,2,2,9,'couro'),C(-.5,y-1.5,-8,5,5,2,mat),C(1,y-.5,-27,2,3,19,mat)]
def machado(y): return [C(1,y,-20,2,2,28,'couro'),C(.5,y-8,-21,3,9,8,'ouro'),C(.5,y+1,-19,3,4,5,'ouro')]
def besta(y): return [C(1,y,-13,2,2,14,'couro'),C(-7,y,-13,18,2,2,'ouro'),C(-8,y,-11,2,2,4,'ouro'),C(10,y,-11,2,2,4,'ouro')]
def cab_porco(n,mat,x=0,y=-13,rz=0,esc=0,olhos='#ffffff',extra=()):
    w=12+esc; return P('cabeca%s'%n,(x,y,-2),(0,0,rz),[C(-w/2,-10,-6,w,10,10,mat,olho('frente',1,3,olhos,2,2),olho('frente',w-3,3,olhos,2,2),*extra),C(-3,-5,-9,6,5,3,mat,('frente',1,1,1,2,'#6b352a'),('frente',4,1,1,2,'#6b352a'))],
      par(P('presa%s_e'%n,(3.5,-2,-7),(0,0,0),[C(0,-3,-1,2,5,2,'osso')]))+par(P('orelha%s_e'%n,(w/2,-8,-1),(0,0,-28),[C(0,0,-2,2,9,5,mat)]))+[P('mandibula%s'%n,(0,0,-2),(0,0,0),[C(-4,0,-4,8,2,8,mat)])])
def braco(nome,lado,x,y,rot,l,w,mat,manga,arma=()):
    a=lado; cx=0 if a>0 else -w
    return P(nome,(a*x,y,0),rot,[C(cx,-3,-w/2,w,l,w,mat),C(cx-.5,-4,-w/2-.5,w+1,6,w+1,manga)]+[dict(c,p=(c['p'][0]+cx+w/2-2,)+tuple(c['p'][1:])) for c in arma])
def pernas(mat,bota,w=8,x=4.5): return patas([(x,12,0,[C(-w/2,-1,-w/2,w,9,w,mat),C(-w/2-.5,8,-w/2-1.5,w+1,4,w+2,bota)])])
M['piglin']=dict(rot='Piglin',tam=(128,128),p=[P('corpo',(0,1,0),(4,0,0),[C(-9,-13,-5,18,16,10,'piglin'),C(-9.5,-3,-5.5,19,8,11,'couro',('frente',7,0,5,3,'#f2c33a')),C(-9.5,-13.5,-5.5,7,9,11,'ouro'),C(-8,5,-4.5,16,7,9,'couro')],
   [cab_porco('','piglin',extra=[('frente',0,0,12,2,'#f2c33a'),('esq',0,0,10,2,'#f2c33a'),('dir',0,0,10,2,'#f2c33a')]),braco('braco_e',1,9,-9,(-20,0,-34),16,6,'piglin','ouro',espada(12,'ouro')),braco('braco_d',-1,9,-9,(-20,0,34),16,6,'piglin','couro',espada(12,'ouro')),braco('braco_e2',1,8,-1,(-62,16,-6),13,5,'piglin','couro',()),braco('braco_d2',-1,8,-1,(-62,-16,6),13,5,'piglin','couro',())]
   +[P('besta',(-2,3,1),(0,0,0),besta(0))])]+pernas('couro','ouro'))
M['piglin_barbaro']=dict(rot='Piglin Bárbaro',tam=(128,128),p=[P('corpo',(0,0,0),(10,0,0),[C(-13,-17,-7,26,16,14,'piglin',('frente',5,3,2,8,'#8d4a37'),('frente',18,5,6,2,'#8d4a37')),C(-10,-1,-6,20,8,12,'negro',('frente',7,1,6,4,'#f2c33a')),C(-9,7,-5,18,6,10,'negro'),C(-13.5,-18,-3,27,5,8,'negro')],
   [cab_porco('','piglin',y=-15,esc=2,olhos='#ff5a2a',extra=[('frente',9,1,1,7,'#8d4a37')]),braco('braco_e',1,13,-11,(-34,0,-20),21,9,'piglin','ouro',machado(15)),braco('braco_d',-1,13,-11,(-34,0,20),21,9,'piglin','ouro',machado(15))]
   +[P('espinho%d'%i,(x,-17,1),(0,0,r),[C(-1.5,-6,-1.5,3,7,3,'osso')]) for i,(x,r) in enumerate([(-10,-24),(-5,-10),(5,10),(10,24)])])]+pernas('negro','ouro',9,5.5))
cost=[C(-7,-9+i*3,-5.5,7,1,1,'ossada') for i in range(4)]
M['piglin_zumbi']=dict(rot='Piglin Zumbi',tam=(128,128),p=[P('corpo',(0,2,0),(16,0,5),[C(-8,-13,-5,16,15,9,'podre',('frente',1,3,7,10,'#3a1d1f'))]+cost+[C(-8.5,2,-5,17,9,10,'couro',('frente',2,3,4,3,'#f2c33a'))],
   [cab_porco('','podre',x=2,rz=8,olhos='#ffe14a',extra=[('frente',7,1,5,6,'#ddd6bf'),olho('frente',9,3,'#ff3a24',2,2),('esq',0,1,6,8,'#ddd6bf')]),cab_porco('2','podre',x=-9,y=-11,rz=-34,esc=-3,olhos='#ffe14a'),braco('braco_e',1,8,-9,(-52,0,-10),17,6,'podre','couro',espada(13,'ouro')),
    braco('braco_d',-1,8,-6,(-30,0,18),18,5,'podre','podre',()),P('braco_d3',(-8,2,0),(-70,-10,0),[C(-3,0,-1.5,3,13,3,'ossada'),C(-4,12,-2.5,5,4,5,'ossada')])])]+pernas('podre','couro',7,4))
# hoglin e zoglin
def hog(rot,mat,juba,zumbi):
    cor=[C(-12,-14,-15,24,22,17,mat),C(-9,-9,2,18,16,16,mat),C(-3,-20,-13,6,7,20,juba),C(-2,-14,7,4,5,10,juba)]
    if zumbi: cor=[C(-12,-14,-15,24,22,17,mat,('esq',4,6,11,12,'#4a2226'),('dir',2,6,11,12,'#4a2226')),C(-9,-9,2,18,16,16,mat,('esq',3,3,9,8,'#4a2226')),C(-2,-19,-13,4,6,5,'ossada'),C(-2,-18,-6,4,5,5,'ossada'),C(-2,-12,4,4,4,4,'ossada')]+[C(s*12-(0 if s>0 else 1),-7+i*3,-11,1,2,11,'ossada') for i in range(4) for s in(1,-1)]
    ol=F if not zumbi else '#ff3a24'
    def ps(n,x,y,z,k): return P('presa%s_e'%n,(x,y,z),(0,-10,0),[C(0,-1,-2,5,4,4,'osso'),C(4,-round(6*k),-4,4,round(6*k)+2,4,'osso'),C(3.5,-round(6*k)-round(5*k),-5,3,round(5*k)+1,3,'osso')])
    return dict(rot=rot,tam=(128,128),p=[P('corpo',(0,4,0),(0,0,0),cor,[P('cabeca',(0,-6,-14),(30,0,0),[C(-9,-7,-14,18,12,16,mat,olho('esq',5,3,ol),olho('dir',9,3,ol),*([('cima',2,2,9,12,'#ddd6bf')] if zumbi else [])),C(-7,-4,-23,14,9,10,'ossada' if zumbi else mat,('frente',2,2,3,3,'#4d1f1a'),('frente',9,2,3,3,'#4d1f1a'))],
        par(ps('',7,1,-19,1))+par(ps('2',9,2,-10,.7))+par(P('orelha_e',(9,-6,0),(0,0,30),[C(0,-1,-3,9,2,6,mat)]))+[P('mandibula',(0,5,-12),(6,0,0),[C(-6,0,-9,12,3,14,'ossada' if zumbi else mat)])]),P('cauda',(0,-5,18),(30,0,0),[C(-1,0,0,2,9,2,juba)])])]
      +patas([(8,11,-8,[C(-4,-3,-4,8,12,8,mat),C(-4.5,9,-5,9,4,9,'casco')]),(6,11,12,[C(-3,-3,-3.5,6,12,7,'ossada' if zumbi else mat),C(-3.5,9,-4,7,4,8,'casco')])]))
M['hoglin']=hog('Hoglin','hoglin','juba',False); M['zoglin']=hog('Zoglin','zoglin','podre',True)
# blaze
def anel(n,q,r,y,l,inc,g=0): return [P('vara%s%d'%(n,i),(round(math.sin(2*math.pi*i/q+g)*r,2),y+(i%2)*2,round(-math.cos(2*math.pi*i/q+g)*r,2)),(inc,-math.degrees(2*math.pi*i/q+g),0),[C(-1.5,0,-1.5,3,l,3,'vara'),C(-2.5,l*.35,-2.2,5,4,4,'blaze')]) for i in range(q)]
M['blaze']=dict(rot='Blaze',tam=(128,128),p=[P('corpo',(0,-2,0),(0,0,0),[C(-4,-6,-4,8,12,8,'fumaca'),C(-3,6,-3,6,8,6,'fumaca'),C(-1.5,14,-1.5,3,6,3,'fumaca'),C(-2.5,-3,-4.5,5,6,1,'nucleo')],
  [P('cabeca',(0,-7,0),(0,0,0),[C(-7,-13,-7,14,13,14,'blaze',olho('frente',1,5,'#fff6c8',4,2),olho('frente',9,5,'#fff6c8',4,2),('frente',1,3,5,1,'#7a3a08'),('frente',8,3,5,1,'#7a3a08'),('frente',4,9,6,2,'#7a3a08'),('frente',5,10,4,1,'#ff5a1a','brilho'))],
     [P('chama%d'%i,(x,-13,z),(0,0,0),[C(-1,-h,-1,3,h,3,'vara')]) for i,(x,z,h) in enumerate([(-6,-5,5),(4,-5,5),(-1,-6,8),(-6,3,6),(4,3,6)])])]+anel('a',8,16,-10,14,12)+anel('b',6,10,7,11,-10,.4))])
# esqueleto wither
def bw(nome,a,y,rot,l,arma): return braco(nome,a,8,y,rot,l,4,'wosso','wosso',arma)
M['esqueleto_wither']=dict(rot='Esqueleto Wither',tam=(128,128),p=[P('corpo',(0,-8,0),(6,0,0),[C(-2,-14,0,4,26,4,'wosso'),C(-10,-15,-3,20,4,8,'wosso')]+[C(-8+i,-10+i*4,-5,16-2*i,2,10,'wosso') for i in range(4)]+[C(-6,8,-4,12,5,8,'wosso'),C(-7,10,-4.5,14,9,2,'negro'),C(-1.5,-7,-3,3,10,3,'nucleo')],
   [P('cabeca',(0,-15,-1),(-6,0,0),[C(-6,-12,-7,12,12,12,'wosso',('frente',1,4,4,3,'#0c0c0f'),('frente',7,4,4,3,'#0c0c0f'),olho('frente',2,5,'#ff7a1e',2,1),olho('frente',8,5,'#ff7a1e',2,1),('frente',5,8,2,1,'#0c0c0f'),('frente',2,10,8,1,'#b9b9c4')),C(-1.5,-16,-6,3,5,10,'pedra')],par(P('chifre_e',(6,-9,-1),(0,0,-18),[C(0,-2,-1.5,5,3,3,'pedra'),C(3,-8,-1.5,3,7,3,'pedra')]))+[P('mandibula',(0,0,-1),(8,0,0),[C(-4.5,0,-5,9,2,8,'wosso')])]),
    bw('braco_e',1,-13,(-78,0,-30),20,espada(16,'pedra')),bw('braco_d',-1,-13,(-78,0,30),20,espada(16,'pedra')),bw('braco_e2',1,-7,(-14,0,-34),17,()),bw('braco_d2',-1,-7,(-14,0,34),17,())])]
  +patas([(4,4,0,[C(-2,-2,-2,4,20,4,'wosso'),C(-3,7,-3,6,3,6,'wosso'),C(-3,17,-6,6,3,9,'wosso')])]))
# wither de duas cabeças
def cw(n,x,rz): return P('pescoco_%s'%n,(x,-14,0),(16,0,rz),[C(-3,-9,-3,6,11,6,'wither_o')],[P('cabeca_%s'%n,(0,-8,0),(-16,0,-rz*.6),[C(-7,-13,-8,14,13,14,'wither',('frente',1,4,5,3,'#0a0a0d'),('frente',8,4,5,3,'#0a0a0d'),olho('frente',2,5,'#8fd8ff',3,1),olho('frente',9,5,'#8fd8ff',3,1),('frente',2,9,10,2,'#c9ced8'),('frente',4,9,1,2,'#0a0a0d'),('frente',7,9,1,2,'#0a0a0d'),('frente',10,9,1,2,'#0a0a0d')),C(-6,-17,-3,3,5,3,'wither_o'),C(3,-17,-3,3,5,3,'wither_o')],[P('mandibula_%s'%n,(0,0,-1),(12,0,0),[C(-5.5,0,-6,11,3,10,'wither')])])])
M['wither']=dict(rot='Wither Mutante',tam=(128,128),p=[P('corpo',(0,-4,0),(0,0,0),[C(-18,-15,-4,36,7,8,'wither'),C(-3,-8,-2.5,6,20,6,'wither_o'),C(-2.5,-19,-2.5,5,5,5,'wither_o',('cima',1,1,3,3,'#8fd8ff','brilho')),C(-3,-6,-4,6,6,3,'wither',('frente',1,1,4,4,'#8fd8ff','brilho'))]+[C(-11+i*1.5,-6+i*5,-4,22-3*i,3,9,'wither') for i in range(3)],
   [cw('e',11,18),cw('d',-11,-18),P('cauda',(0,11,1),(28,0,0),[C(-2.5,0,-2.5,5,11,5,'wither_o'),C(-1.5,11,-1.5,3,7,3,'wither_o')])]
   +par(P('braco_e',(17,-9,0),(-16,0,-12),[C(-2,0,-2,5,14,5,'wither_o'),C(-2.5,13,-3,6,4,7,'wither'),C(-2,17,-4,1,4,2,'ossada'),C(0,17,-4,1,4,2,'ossada'),C(2,17,-4,1,4,2,'ossada')])))])
if __name__=='__main__':
    sai=sys.argv[1]; os.makedirs(sai,exist_ok=True); todos=dict(M); todos['allay']=dict(M1['allay'],rot='Allay')
    for n,m in todos.items():
        T,B=monta(n,m); q=list(quads(m['p'])); ys=[(a[0]+k)[1] for a in q for k in(0,a[1],a[2],a[1]+a[2])]; alt=max(ys)-min(ys); meio=(max(ys)+min(ys))/2
        for p in m['p']: p['p']=(p['p'][0],p['p'][1]-meio+2,p['p'][2])
        f=np.concatenate([foto(m,T,B,y,330,min(4.6,265/alt),12) for y in(32,90,205)],1)
        png(f'{sai}/{n}.png',np.concatenate([f,np.full(f.shape[:2]+(1,),255)],2)); print(n,m['tam'],'altura em blocos',round(alt/16,1))
