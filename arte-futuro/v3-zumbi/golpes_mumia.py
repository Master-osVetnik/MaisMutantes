#!/usr/bin/env python3
"""Golpe da Múmia: lança as faixas, que enrolam o jogador e o prendem no lugar, sem puxar; ela vem andando.
O bicho é o de deserto.py (A), sem mudar textura nem peça. Uso: source ambiente.sh; $PY golpes_mumia.py. Refaz golpes-mumia.png."""
from golpes_comum import *
import deserto
FX='x:faixa'
def mumia(corpo=(5,0,0),cab=(4,0,6),bd=(.02,.30,-1),be=(-.02,.14,-1),pernas=(-6,9),fitas=True,dz=0):
    """fitas=False: as pontas soltas das mãos somem, porque acabaram de ser lançadas"""
    m,T,B=pronto('deserto_a',deserto.a()); g=lambda n:acha(m['p'],n); Rt=gerar.rot(corpo); g('corpo')['r']=corpo; g('cabeca')['r']=rel(Rt,gerar.rot(cab))
    for l,d in(('d',bd),('e',be)):
        R=eixo(d,(0,-1,0) if abs(uni(d)[1])<.9 else (0,0,-1)); g('braco_'+l)['r']=rel(Rt,R); mao_=g(f'braco_{l}_mao')
        if not fitas: mao_['f']=[]
        else:
            for i,q in enumerate(mao_['f']): q['r']=rel(R,gerar.rot((-6+8*i,12*(i*2-1),0)))
    g('perna_d')['r']=(pernas[0],4,2); g('perna_e')['r']=(pernas[1],-4,-2); return poe((m,T,B),(0,0,dz))
def _pano(face,w,h,rng):
    """faixa solta vista de frente: beiradas escuras, como a das voltas do corpo"""
    a=comum_mat('x:faixa','frente',w,h,rng); a[...,:3]=pega('white_wool')[np.arange(h)%16][:,np.arange(w)%16,:3]*cor('#dcc692')/255*1.04*(.95+.05*gerar.LUZ[face])
    if w>2: a[:,[0,-1],:3]*=.80
    return a
from comum import _mat as comum_mat
DESENHO['pano_f']=_pano
def faixa_voando(n,a,b,onda=2.2,giro=0,voltas=1.3,larg=5,enrola=True):
    """fita inteira no ar, solta da mão: ondula ao longo do caminho e a ponta vem enrolada em laço, para abraçar o alvo"""
    a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.linalg.norm(d); N=max(4,int(L/4)); pt=lambda t:a+d*t+np.array([onda*.5*math.cos(t*voltas*6.28+giro),onda*math.sin(t*voltas*6.28+giro),0]); ps=[]
    def seg(i,p,q): v=q-p; l=int(math.ceil(np.linalg.norm(v)))+1; ps.append(P(f'{n}{i}',tuple(p),euler(eixo(v,(-.8,-.6,0))),[C(-larg/2,0,-.5,larg,l,1,'pano_f')]))      # 1 de grossura e meio de lado: aparece de qualquer ângulo
    for i in range(N): seg(i,pt(i/N),pt((i+1)/N))
    if enrola:
        c=pt(1)+np.array([0,-5.5,0]); r=5.5
        for j in range(8): f=lambda k:c+np.array([0,(r-k*.28)*math.cos(k*.8),-(r-k*.28)*math.sin(k*.8)]); seg(100+j,f(j),f(j+1))
    return ps
def lancadas(k): 
    """k de 0 a 1: quanto já voou (0 = saindo da mão, 1 = no jogador)"""
    z0,z1=-26-k*8,-42-k*42; return monta('voando',dict(tam=(128,64),p=faixa_voando('va',(-9,-13,z0),(-7,-6+k*4,z1))+faixa_voando('vb',(9,-10,z0-3),(6,3+k*4,z1+9),giro=2.2)))
def voltas():
    """faixas em volta do jogador: 7 voltas tortas, com vãos em que se vê a roupa, e duas pontas presas no chão. Peças do jogo: filhas do corpo do jogador"""
    ps=[]
    for i,(y,h,t,w,d) in enumerate(((1,3,7,17,5),(4.5,3,-8,17,5),(8,3,6,17,5),(11,3,-5,14,5),(14.5,3,9,9,5),(18,3,-8,9,5),(21,2,4,9,5))): ps.append(P(f'volta{i}',(0,y+h/2,0),(0,0,t),[C(-w/2,-h/2,-d/2,w,h,d,'volta')]))
    ps.append(P('ponta_a',(4,2,-2.6),(-8,0,-24),[C(-1.5,0,0,3,9,0,'tira:faixa')]))
    for n,x,z,r in(('presa_d',-4,-1,(0,0,38)),('presa_e',4,1,(0,0,-38)),('presa_t',0,2.4,(38,0,0))): ps.append(P(n,(x,16.5,z),r,[C(-1.5,0,0,3,10,0,'pano_f')]))
    return ps
def _volta(face,w,h,rng):
    if face in('cima','baixo'): return np.zeros((h,w,4))
    a=pega('white_wool')[np.arange(h)%16][:,(np.arange(w)+rng.randrange(16))%16].copy(); a[...,:3]*=cor('#dcc692')/255*1.05*gerar.LUZ[face]**.55; a[...,3]=255; a[-1,:,:3]*=.74; a[0,:,:3]*=1.05; return a
DESENHO['volta']=_volta
preso=lambda z,r=(0,0,0),cab=(0,0,0):jogador(z,bracos='junto',pernas=(0,0),extra=voltas(),r=r,cab=cab)
Z=-82
CENAS=[
 ('1. Aviso: puxa os braços para trás',lambda:junta(mumia(corpo=(-12,0,0),cab=(-2,0,4),bd=(-.45,-.55,.55),be=(.45,-.45,.6),pernas=(-12,14)),jogador(Z))),
 ('2. Lança: as faixas se soltam das mãos',lambda:junta(mumia(corpo=(20,0,0),cab=(4,0,4),bd=(.05,.0,-1),be=(-.05,.10,-1),pernas=(-24,22),fitas=False),lancadas(.45),jogador(Z))),
 ('3. Enrolou: preso no lugar, sem ser puxado',lambda:junta(mumia(corpo=(12,0,0),bd=(.05,.12,-1),be=(-.05,.22,-1),pernas=(-10,12),fitas=False),preso(Z,(0,0,3)))),
 ('4. Ela vem andando',lambda:junta(mumia(corpo=(9,0,4),cab=(4,0,-6),bd=(.05,.02,-1),be=(-.05,.2,-1),pernas=(24,-24),fitas=False,dz=-38),preso(Z,(-4,0,-4),(-8,0,0))))]
if __name__=='__main__':
    cs=[(l,poe(f(),(0,0,38))) for l,f in CENAS]; fo=lambda c,y,p:foto_chao(c,y,4.6,1500,p); L=[]
    for par in(cs[:2],cs[2:]): L+=[linha([fo(c,90,6) for _,c in par],[l for l,_ in par]),linha([fo(c,38,14) for _,c in par],['3/4']*2)]
    L+=[titulo('JOGADOR ENROLADO'),linha([foto_chao(preso(0),y,10,1000,12) for y in(180,145,90,0)],['frente','3/4','lado','costas'])]
    salva(AQUI+'/golpes-mumia.png',L)
