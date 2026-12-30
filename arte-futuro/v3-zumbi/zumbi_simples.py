"""Zumbi Mutante, versões simples: D Espichado, E Peito Estufado, F Queixo Caído. Só o corpo e a roupa mudam; nada na mão."""
from comum import *
CAB='p:zumbi:0,0,8,8,8'; BRA='p:zumbi:40,16,4,12,4'; PER='p:zumbi:0,16,4,12,4'
CAMISA='p:zumbi:16,16,8,12,4:2,9~topo'; PELE='p:zumbi:40,16,4,12,4:5,12~topo'; MANGA='p:zumbi:40,16,4,12,4:0,3'; CALCA='p:zumbi:0,16,4,12,4:0,9'; PE='p:zumbi:0,16,4,12,4:10,12~topo'
BR2=('frente','tras','dir','esq')
def passos(pose): return {'parado':((-7,4,1.5),(8,-4,-1.5)),'andando':((-27,0,1),(25,0,-1)),'ataque':((-22,0,4),(20,0,-4))}[pose]
def d(pose='parado'):
    """cresceu demais para a roupa: braços e pernas compridos, camisa e calça curtas"""
    at=pose=='ataque'; Rt=gerar.rot({'parado':(4,0,0),'andando':(8,0,0),'ataque':(20,0,0)}[pose])
    cab=P('cabeca',(0,-18,-.5),rel(Rt,gerar.rot((4,0,-5))),[C(-6,-12,-6.5,12,12,12,CAB,*rosto('zumbi',12,12))])
    def braco(l,s):
        dd={'parado':(.03*s,.10,-1),'andando':(.03*s,.02 if s<0 else .20,-1),'ataque':(.10*s,-.62 if s<0 else .42,-.80)}[pose]
        q=mao('braco_'+l,(9.8*s,-15.5,0),Rt,dd,5,35,5,PELE,frente=(0,-1,0)); q['c'].append(C(-3,-3.5,-3,6,9,6,MANGA+'~barra2')); return q
    corpo=P('corpo',(0,0,0),euler(Rt),[C(-7,-18,-4,14,18,8,PELE,('frente',6,13,2,1,'#33501f')),C(-7.5,-18.4,-4.5,15,11,9,CAMISA+'~barra3'),C(-7.4,-2,-4.4,15,3,9,'p:zumbi:0,16,4,12,4:0,3')],[cab,braco('d',-1),braco('e',1)])
    rs=passos(pose); p=lambda n,s,r:perna(n,3.7*s,0,0,r,6,23,6,PELE,C(-3.5,-1,-3.5,7,13,7,CALCA+'~barra3'),C(-3.5,21,-3.5,7,3,7,PE))
    return dict(tam=(128,128),p=[corpo,p('perna_d',-1,rs[0]),p('perna_e',1,rs[1])])
def _aberta(face,w,h,rng):
    """a camisa de sempre, pequena para o peito: abriu na frente e a barra virou tiras"""
    a=_mat(CAMISA,face,w,h,rng)
    if face=='baixo': a[...,3]=0
    if face in BR2:
        y=4
        for x in range(w):
            if x%3==0: y=rng.choice((0,2,3,5,6))
            if y: a[h-y:,x,3]=0
        if face=='frente':
            for y in range(1,h):                    # rasgo no meio do peito, que abre para baixo
                m=2.6+y*.42; x0=int(w/2-m)+(y//2)%2; x1=int(w/2+m)-(y//3)%2; a[y,x0:x1,3]=0; a[y,max(0,x0-1),:3]*=.72; a[y,min(w-1,x1),:3]*=.72
    return a
from comum import _mat
DESENHO['camisa_aberta']=_aberta
def e(pose='parado'):
    """a caixa do peito cresceu para a frente e para os lados e estourou a camisa"""
    at=pose=='ataque'; Rt=gerar.rot({'parado':(-3,0,0),'andando':(3,0,0),'ataque':(-14,0,0)}[pose])
    cab=P('cabeca',(0,-21,-1),rel(Rt,gerar.rot((4 if not at else 2,0,3))),[C(-6.5,-12.5,-7,13,13,13,CAB,*rosto('zumbi',13,13))])
    cos=[('frente',11,1,2,12,'#7d9660')]           # osso do meio e costelas marcando a pele
    for i in range(4):
        n=8-i
        for x in(11-n,13): cos+=[('frente',x,2+i*3,n,1,'#8fa671'),('frente',x,3+i*3,n,1,'#33501f')]
    def braco(l,s):
        dd={'parado':(.02*s,.06,-1),'andando':(.02*s,-.03 if s<0 else .16,-1),'ataque':(.34*s,-.80,-.55)}[pose]
        q=mao('braco_'+l,(15*s,-16,-1),Rt,dd,7,23,7,PELE,frente=(0,-1,0)); q['c'].append(C(-4,-3.6,-4,8,9,8,MANGA+'~barra4')); return q
    corpo=P('corpo',(0,3,0),euler(Rt),[C(-12,-20,-9,24,14,15,PELE,*cos),C(-12.6,-20.6,-9.5,25,15,16,'camisa_aberta'),C(-7.5,-7,-5,15,8,10,PELE,('frente',7,3,2,1,'#33501f')),C(-8,-1,-5.5,16,3,11,'p:zumbi:0,16,4,12,4:0,3')],[cab,braco('d',-1),braco('e',1)])
    rs=passos(pose); p=lambda n,s,r:perna(n,4.3*s,3,0,r,7,20,7,PER)
    return dict(tam=(128,128),p=[corpo,p('perna_d',-1,rs[0]),p('perna_e',1,rs[1])])
def f(pose='parado'):
    """pescoço mole e queixo solto: a cabeça tomba no ombro e um olho ficou aceso"""
    at=pose=='ataque'; Rt=gerar.rot({'parado':(6,0,-5),'andando':(12,0,-6),'ataque':(24,0,0)}[pose])
    ab={'parado':24,'andando':28,'ataque':38}[pose]; tomba=(4,0,30) if not at else (-14,0,20)
    ol=rosto('zumbi',14,14); ol[1]=ol[1][:5]+('#f3f7b0','brilho'); ol.append(('frente',10,8,1,1,'#ffffff','brilho'))
    queixo=P('queixo',(0,-4.5,4),(ab,0,0),[C(-6.5,0,-11.5,13,4,12,'p:zumbi:0,0,8,8,8:6,8~vaziocima'),C(-5.5,.6,-10.5,11,1,10,'s:nether_wart_block~calmo~luz.55')])
    cab=P('cabeca',(1,-19,-1),rel(Rt,gerar.rot(tomba)),[C(-7,-14.5,-7.5,14,10,14,'p:zumbi:0,0,8,8,8:0,6',*ol),C(-5.5,-4.5,-4 if not at else -5.5,11,5 if not at else 8,9 if not at else 10,'s:nether_wart_block~calmo~luz.4'),C(-7,-4.6,1,14,4,5,PELE)],[queixo])
    def braco(l,s):
        dd={'parado':(.04*s,.02 if s<0 else .42,-1),'andando':(.04*s,-.05 if s<0 else .50,-1),'ataque':(.30*s,.05,-1)}[pose]
        q=mao('braco_'+l,(11.3*s,-16,0),Rt,dd,7,23,7,BRA,frente=(0,-1,0)); return q
    corpo=P('corpo',(0,2,0),euler(Rt),[C(-8,-19.5,-4.5,16,21,9,'p:zumbi:16,16,8,12,4:2,12~topo'),C(-3.5,-21,-3.5,7,3,7,PELE)],[cab,braco('d',-1),braco('e',1)])
    rs=passos(pose); return dict(tam=(128,128),p=[corpo,perna('perna_d',-4.2,2,0,rs[0],7,20,7,PER),perna('perna_e',4.2,2,0,rs[1],7,20,7,PER)])
