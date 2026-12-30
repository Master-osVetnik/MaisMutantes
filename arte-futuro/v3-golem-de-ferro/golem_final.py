#!/usr/bin/env python3
"""Golem de Ferro Mutante ESCOLHIDO: F1 (Nós dos Dedos), 4 blocos de altura. Desenho fechado: não mudar corpo, rosto nem mãos.
As caixas e a pele são sempre as mesmas; pose = só girar e deslocar peças, como no jogo. Medidas em pixels (16 = 1 bloco), chão em y=24, frente em -z.
Uso: source ambiente.sh; $PY golem_final.py. Refaz golem-F-final.png e pronto/ (peças, textura e brilho)."""
import copy,shutil
from golem_f import *
import golem_f
K=1.25; NOME='ferro_fg'
_arv={}; _c=golem_f.conv
def _espia(k,*a): _arv[k['n']]=k; return _c(k,*a)
golem_f.conv=_espia; MODELO=pronto(NOME,golem_f.golem_f(1,'parado',K)); golem_f.conv=_c   # pinta uma vez; as caixas ficam com o lugar na textura
RESM=gerar.RES
def _no_(k,n):
    if k['n']==n: return k
    for q in k['f']:
        r=_no_(q,n)
        if r: return r
T0=_arv['corpo']; IT=T0['R'].T
OM={l:IT@(_no_(T0,'braco_'+l)['p']-T0['p']) for l in 'de'}                    # ombro, preso ao corpo
RO={l:IT@_no_(T0,'ombro_'+l)['R'] for l in 'de'}
_d=lambda a,b:float(np.linalg.norm(_no_(T0,a)['p']-_no_(T0,b)['p']))
L={l:(_d('braco_'+l,'ante_'+l),_d('ante_'+l,'punho_'+l)) for l in 'de'}       # braço e antebraço
MX={l:sum(v)-.15 for l,v in L.items()}; ASSENTO=MODELO[0]['p'][0]['p'][1]-T0['p'][1]   # MX: alcance de cada braço
def _pol(l): p=_no_(T0,'punho_'+l); q=p['f'][0]; return p['R'].T@(q['p']-p['p']),p['R'].T@q['R']
POL={l:_pol(l) for l in 'de'}
def eixo_braco(v):
    """giro do braço em volta do ombro, sem virada brusca entre baixo, frente e cima"""
    v=uni(v); a=np.arctan2(-v[2],v[1]); return eixo(v,(0,-np.sin(a),-np.cos(a)))
GIRO={n+l:eixo_braco(_no_(T0,m+l)['p']-_no_(T0,n+l)['p']).T@_no_(T0,n+l)['R'] for l in 'de' for n,m in(('braco_','ante_'),('ante_','punho_'))}
def pose(T=(7,13,40),cab=(-27,-7,6),d=None,e=None,per=((14,0),(16,0)),alca=False,cot=.3):
    """T: (y, z, inclinação) do corpo, na medida de 3,2 blocos; cab: (y, z) no corpo e inclinação no mundo; per: (z, giro) das pernas.
    d, e: mãos (lugar do pulso em pixels, matriz). Se a mão estiver longe demais, chega até onde o braço alcança."""
    k=copy.deepcopy(T0); G=lambda y:(y-24)*K+24
    k['p']=np.array((0,G(T[0]),T[1]*K)); k['R']=R_(T[2],0,0); f=[]
    c=_no_(k,'cabeca'); c['p']=loc(k,(0,cab[0]*K,cab[1]*K)); c['R']=R_(cab[2],0,0); f.append(c)
    for l,s,m in(('d',-1,d),('e',1,e)):
        b,a,p,o=(_no_(k,x+l) for x in('braco_','ante_','punho_','ombro_')); om=loc(k,OM[l])
        if m is None: m=(_no_(T0,'punho_'+l)['p'],_no_(T0,'punho_'+l)['R'])
        pu,Rp=np.array(m[0],float),m[1]; v=pu-om; n=np.linalg.norm(v)
        if n>MX[l]: pu=om+v/n*MX[l]; pose.falta=max(pose.falta,n-MX[l])
        co=ik(om,pu,*L[l],(s*cot,0,1)); b['p']=om; b['R']=eixo_braco(co-om)@GIRO['braco_'+l]; a['p']=co; a['R']=eixo_braco(pu-co)@GIRO['ante_'+l]; p['p']=pu; p['R']=Rp; o['p']=om; o['R']=k['R']@RO[l]
        q=p['f'][0]; q['p']=pu+Rp@POL[l][0]; q['R']=Rp@POL[l][1]; b['f']=[a,o]; f.append(b)
    k['f']=f; ps=[k]
    for n,x,(z,r) in(('perna_d',-8.5,per[0]),('perna_e',8.5,per[1])): q=copy.deepcopy(_arv[n]); q['p']=np.array((q['p'][0],q['p'][1],z*K)); q['R']=R_(r,0,0); ps.append(q)
    ps=[conv(q) for q in ps]
    for q in ps: q['p']=(q['p'][0],q['p'][1]+ASSENTO,q['p'][2])
    return (dict(tam=MODELO[0]['tam'],p=ps),MODELO[1],MODELO[2])
pose.falta=0
punho=lambda s:R_(0,s*20,0)                      # mão apoiada no chão
if __name__=='__main__':
    def antigo(t,y,E): i,_=desenho.foto(t,y,esc=E,L=1700,pitch=10); return i,(abs(i-FUNDO).max(-1)>1)
    COM=desenho.m('iron_golem','iron_golem/iron_golem'); JOG=desenho.m('player','player/wide/steve',.9375); E=7
    a,b=medidas(MODELO[0]); print('peças',conta(MODELO[0]),'blocos (l,a,p)',np.round((b-a)/16,2))
    x=pose(); print('pose() repete o modelo: diferença máxima',round(max(abs(p[0]-q[0]).max() for p,q in zip(gerar.quads(MODELO[0]['p']),gerar.quads(x[0]['p']))),3),'pixel')
    f=lambda y:foto(MODELO,y,E,2000); A=lambda ims:int(max(np.ptp(np.where(k)[0]) for _,k in ims))+100
    Ls=[]
    for ys,ls in(((0,35),('jogador','comum','frente','3/4')),((90,205),('','','lado','costas'))): ims=[antigo(JOG,ys[0] if ys[0]!=90 else 90,E),antigo(COM,ys[0],E)]+[f(y) for y in ys]; Ls.append((ims,ls,A(ims)))
    salva(AQUI+'/golem-F-final.png',Ls)
    os.makedirs(AQUI+'/pronto',exist_ok=True)
    for o,n in((f'modelos/{NOME}.json','golem_de_ferro.json'),(f'textures/entity/{NOME}.png','golem_de_ferro.png'),(f'textures/entity/{NOME}_brilho.png','golem_de_ferro_brilho.png')): shutil.copyfile(f'{RESM}/{o}',f'{AQUI}/pronto/{n}')
