#!/usr/bin/env python3
"""Cinco Golens de Neve Mutantes: em cada um a neve se acumulou em um lugar. Parados e jogando a pedra de gelo. Uso: neve5.py [pasta]"""
from golem_neve import *
import base,math
from opcoes import nev_ori
AZ='#a4c6da'; SB='#dcedf5'; BR='#f0fbff'; CL='#fafeff'
_ant=gerar.pinta
def pinta(mat,face,w,h,rng):
    """nf fofa, nc em camadas, np compactada, ng granulada; com _t no fim: tronco, com sombra onde o braço encosta; gelo: textura do jogo"""
    b=mat.split('_')[0]; a=np.zeros((h,w,4))
    if mat=='gelo': t=np.tile(desenho.tex('b:packed_ice'),(2,3,1))[:h,:w]; a[:]=t; a[...,:3]*=LUZ[face]; a[...,3]=255; return a
    if b not in('nf','nc','np','ng'): return _ant(mat,face,w,h,rng)
    m=np.zeros((h,w,3))+cor(BR); s,c,f=cor(SB),cor(CL),cor(AZ); lado=face not in('cima','baixo')
    def placa(tom,n,l0,l1,al,k=1):
        for _ in range(int(n)):
            x,y=rng.randrange(-2,w),rng.randrange(0,h); l=rng.randrange(l0,l1)
            for j in range(al): z=slice(max(0,x+(j>0)),max(0,x+l-(j>0))); y2=min(h-1,y+j); m[y2,z]=m[y2,z]*(1-k)+tom*k
    if b=='nf' or (b=='nc' and not lado): placa(s,w*h/34,2,6,2); placa(c,w*h/34,2,6,2)
    elif b=='np': placa(s,w*h/75,4,9,3,.6); placa(c,w*h/75,4,9,3,.8)
    elif b=='ng': placa(s,w*h/11,1,3,1); placa(c,w*h/14,1,3,1); placa(f,w*h/90,1,2,1,.45)
    else:
        y=0
        while y<h:                                  # degraus de neve caída: luz em cima, sombra embaixo, borda ondulada
            al=rng.choice((5,6,7)); d=0
            for x in range(w):
                if x%3==0: d=max(-1,min(1,d+rng.choice((-1,0,0,1))))
                y0=y+d; y1=y+al+d-1
                if 0<=y0<h and y: m[y0,x]=c
                if 0<=y1<h and y+al<h: m[y1,x]=s*.72+f*.28
            y+=al
    if lado and h>4: t=np.linspace(0,1,h)[:,None,None]**2*.5; m=m*(1-t)+f*t; m[-1]=m[-1]*.5+f*.5
    if mat.endswith('_t') and face in('esq','dir'): m=m*.72+cor('#8fb3c9')*.28
    m*={'cima':1.0,'frente':.985,'dir':.95,'esq':.95,'tras':.94,'baixo':.80}[face]; m*=1+np.array([[rng.uniform(-.012,.012) for _ in range(w)] for _ in range(h)])[...,None]
    a[...,:3]=np.clip(m,0,255); a[...,3]=255; return a
gerar.pinta=pinta
def cab(y,z,rx=0): return P('cabeca',(0,y,z),(rx,0,0),[C(-8,-15,-8,16,16,16,'abobora')])
def dedos(l,y,a): q=l//3; return [('frente',x,y,1,a,DOBRA) for x in(q,l-1-q)]
def perna(x,y,l,p,mat,pe,z=1,rz=0,ry=-8):
    """perna reta com pé largo; y é o quadril"""
    L,A,D=pe; c=24-A-y; return par(P('perna_e',(x,y,z),(0,ry,rz),[C(-l/2,-2,-p/2,l,c+4,p,mat)],[P('pe_e',(0,c,0),(0,0,-rz),[C(-L/2,0,-D/2-2,L,A,D,mat)])]))
def bracos(joga,rp,br,e,d,abre=24,dobra=-55,uma=False,sobe=0):
    """parado: e e d são as poses de cada braço. Jogando: braços para cima (ou só o direito, com o outro apontando), já descontada a inclinação rp do peito"""
    if not joga: return [br(*e),espelha(br(*d))]
    def mira(a,dx,dy,dz,dob):
        v=gerar.rot((rp,0,0)).T@(np.array([dx,dy,dz],float)/np.linalg.norm([dx,dy,dz])); a['p']=(a['p'][0]+sobe,a['p'][1],a['p'][2]+sobe); a['r']=(math.degrees(math.asin(v[2])),0,math.degrees(math.atan2(-v[0],v[1]))); k=a['f'][0]; k['r']=(0,0,dob)
        for f in k['f']: f['r']=(0,0,0)
        return a
    t=math.radians(abre); alto=lambda: mira(br(*e),math.sin(t),-math.cos(t),.14,dobra); return [mira(br(*e),.35,.35,-.9,0) if uma else alto(),espelha(alto())]
def ombros(j=False):
    n='nf'; rp=-9 if j else 10
    def br(rx,rz,cot): return P('braco_e',(15,-13,1),(rx,0,rz),[C(-4,-7,-8,16,13,16,n),C(-2,-10,-6,12,3,12,n),C(0,-12,-4,8,2,8,n),C(0,5,-4,8,10,8,n)],[P('antebraco_e',(4,15,0),(cot,0,-rz*.8),[C(-6,-1,-7,12,12,13,n,*dedos(12,6,6))])])
    return [P('peito',(0,-3,0),(rp,0,0),[C(-12,-17,-8,24,17,15,n+'_t',*botao(10,6),*botao(10,12)),C(-9,-21,-5,18,4,13,n),C(-9,-15,7,18,11,3,n),C(-6,-13,10,12,7,2,n)],[cab(-17,-5,-7)]+bracos(j,rp,br,(-24,-22,-26),(24,-26,-30),38,-76,sobe=3)),
        P('barriga',(0,-4,0),(0,0,0),[C(-8,0,-6,16,12,12,n,*botao(6,5))])]+perna(5,7,8,8,n,(10,4,12))
def avalanche(j=False):
    n='nc'; rp=-4 if j else 12
    def br(rx,cot): return P('braco_e',(15,-5,-1),(rx,0,-6),[C(-4,-4,-5,9,14,10,n)],[P('antebraco_e',(.5,8,0),(cot,0,6),[C(-5,-1,-6,11,14,12,n,*dedos(11,8,6))])])
    return [P('peito',(0,8,3),(rp,0,0),[C(-12,-19,-8,24,20,15,n+'_t',*botao(10,11)),C(-16,-28,-3,32,20,25,n),C(-13,-33,0,26,5,20,n),C(-9,-37,4,18,4,14,n)],[cab(-15,-9,-12)]+bracos(j,rp,br,(-34,8),(-20,-2),64,-6,True))]+perna(6,9,9,9,n,(11,4,13),z=8)
def bolao(j=False):
    n='np'
    def br(rx,rz): return P('braco_e',(16,-8,0),(rx,0,rz),[C(-4,-4,-4,9,18,9,n)],[P('antebraco_e',(.5,14,0),(-14,0,18),[C(-6,-1,-6,12,12,12,n,*dedos(12,6,5))])])
    fat=lambda l,p,y,a,*e: C(-l/2,y,-p/2,l,a,p,n+'_t',*e)
    b=[fat(22,18,-16,3),fat(30,26,-13,4),fat(36,32,-9,15,*botao(16,0),*botao(16,6),*botao(16,12)),fat(31,27,6,4),fat(23,19,10,3)]      # fatias que fazem a bola
    return [P('barriga',(0,1,0),(-6 if j else 0,0,0),b),P('peito',(0,1,0),(0,0,0),[],[cab(-15,-3,4)]+bracos(j,0,br,(-22,-58),(16,-50),24,-50))]+perna(7.5,15,10,10,n,(12,4,14),ry=-14)
def punhos(j=False):
    n='ng'; rp=-10 if j else 14
    def br(rx,rz,cot): return P('braco_e',(10,-13,0),(rx,0,rz),[C(-3,-4,-4,8,20,8,n)],[P('antebraco_e',(1,13,0),(-rx+cot,0,-rz),[C(-1,-1,-1,3,3,3,n)],[P('mao_e',(1,2,0),(-14-cot,0,0),[C(-9,1,-9,18,16,18,'np',*dedos(18,9,7)),C(-7,-2,-7,14,3,14,'np')])])])
    return [P('peito',(0,-1,1),(rp,0,0),[C(-10,-16,-6,20,17,13,n+'_t',*botao(8,6),*botao(8,11)),C(-7,-18,-4,14,2,10,n)],[cab(-15,-5,-12)]+bracos(j,rp,br,(-38,-42,-4),(8,-42,-4),54,-66)),
        P('barriga',(0,-2,1),(0,0,0),[C(-7,0,-5,14,11,11,n)])]+perna(4.5,7,7,8,n,(9,4,11),z=2)
def montanha(j=False):
    n='nc'; rp=-8 if j else 7
    def br(rx,cot): return P('braco_e',(10,-11,0),(rx,0,-50),[C(-3,-3,-4,7,16,8,n)],[P('antebraco_e',(.5,12,0),(cot,0,40),[C(-3,-2,-4,7,8,8,n),C(-5,6,-5,10,9,10,n,*dedos(10,4,5))])])
    pr=par(P('perna_e',(11,2,1),(0,-8,0),[C(-6,-5,-6,11,10,13,n),C(-7,3,-8,14,12,17,n),C(-9,14,-11,19,8,22,n)]))
    return [P('barriga',(0,-6,0),(0,0,0),[C(-11,-2,-6,22,9,13,n,*botao(9,3))]),P('peito',(0,-6,0),(rp,0,0),[C(-9,-15,-6,18,15,12,n+'_t',*botao(7,6),*botao(7,11))],[cab(-14,-3,-4)]+bracos(j,rp,br,(-26,-14),(12,-10),42,-60))]+pr
OP=[('1. Ombros nevados',ombros),('2. Avalanche nas costas',avalanche),('3. Bolão',bolao),('4. Punhos de bola de neve',punhos),('5. Pernas de montanha',montanha)]
def pontos(ps): return np.array([o+i*a+k*b for o,a,b,_ in gerar.quads(ps) for i in(0,1) for k in(0,1)])
def pega(p,n):
    """pontos, já na posição final, das peças cujo nome começa com n"""
    r=[]
    def v(ps,R,t):
        for q in ps:
            t2=t+R@np.array(q['p'],float); R2=R@gerar.rot(q['r'])
            if q['n'].startswith(n): r.extend(t2+R2@(np.array(c['p'])+np.array(c['t'])*[i,k,l]) for c in q['c'] for i in(0,1) for k in(0,1) for l in(0,1))
            v(q['f'],R2,t2)
    v(p,np.eye(3),np.zeros(3)); return np.array(r)
def pedra(): return [C(-13,-15,-8,26,15,16,'gelo'),C(-9,-19,-6,17,4,12,'gelo'),C(-10,-12,-11,18,10,22,'gelo')]
def jogando(f):
    p=f(True); m='mao' if len(pega(p,'mao')) else 'antebraco'; d=pega(p,m+'_d'); uma=f is avalanche; q=d if uma else np.concatenate([d,pega(p,m+'_e')]); y=q[:,1].min(); c=(q.min(0)+q.max(0))/2
    ab=pega(p,'cabeca'); folga=ab[:,1].min()-(y+1.5); print('  arremesso: folga da pedra sobre a abóbora',round(folga,1),'mãos em x',q[:,0].min().round(1),q[:,0].max().round(1))
    return dict(tam=(128,128),p=p+[P('pedra',(c[0]-3 if uma else 0,y+1.5,c[2]-(3 if uma else 0)),(0,0,-5 if uma else 3),pedra())])
def jogo(t,yaw,esc,S=1200): i,_=desenho.foto(t,yaw,esc=esc,L=S,pitch=10); return i,(abs(i-FUNDO).max(-1)>1)
if __name__=='__main__':
    sai=sys.argv[1] if len(sys.argv)>1 else AQUI; E=6; o=nev_ori(); ms=[]; ls=[]
    for i,(l,f) in enumerate(OP):
        m=monta('neve_op%d'%i,dict(tam=(128,128),p=f())); q=pontos(m[0]['p']); print(l,'alto %.2f fundo %.2f largo %.2f'%((24-q[:,1].min())/16,(24-q[:,1].max())/16,np.ptp(q[:,0])/16),len(list(gerar.caixas(m[0]['p']))),'caixas')
        g=monta('neve_joga%d'%i,jogando(f)); ms.append((l,m)); ls.append(([jogo(o,40,E)]+[foto(m,y,E) for y in(0,40,90,205)]+[preta(foto(m,40,E)),foto(g,30,4.2)],[l,'frente','3/4','lado','costas','silhueta','arremesso (menor)'],450))
    _f=fila; base.fila=lambda i,a:_f(i,a,larg=390)
    salva(f'{sai}/golem-de-neve-5-opcoes.png',ls); salva(f'{sai}/golem-de-neve-5-lado-a-lado.png',[([foto(m,40,E) for _,m in ms],[l for l,_ in ms],450)])
