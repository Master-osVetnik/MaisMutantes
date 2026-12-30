#!/usr/bin/env python3
"""Uso: source ambiente.sh; $PY exporta.py. Leva os desenhos APROVADOS (Zumbi K, Afogado F, Múmia A, golpes e ícones) para pronto/, no formato do mod, sem mudar forma nem pintura.
Pose: {peça: [posição, giro em graus, escala]}. Só dois números mudaram, a pedido: o Afogado murcha mais depois do vômito e encolhe mais antes da barrigada. arte/v3_zumbi.py copia pronto/ para o mod."""
from golpes_comum import *
import json,copy,golpes_zumbi as GZ,golpes_mumia as GM,golpe_barrigada as GB,itens_trio as IT,afogado_simples as W,deserto,zumbi_final as ZF
SAI=AQUI+'/pronto'; os.makedirs(SAI,exist_ok=True); NUM=lambda v:[round(float(x),4) for x in v]
def grava(c,o): json.dump(o,open(f'{SAI}/{c}.json','w'),separators=(',',':'))
def forma(nome,mTB,brilho=False):
    m,T,B=mTB; js=lambda p:dict(n=p['n'],p=NUM(p['p']),r=NUM(p['r']),c=[[*c['uv'],*NUM(c['p']),*c['t']] for c in p['c']],f=[js(x) for x in p['f']])
    nomes=list(todas(m['p'])); assert len(nomes)==len(set(nomes)),nomes
    assert T.shape[:2]==(m['tam'][1],m['tam'][0]),(nome,T.shape,m['tam'])
    grava(nome,dict(largura=m['tam'][0],altura=m['tam'][1],pecas=[js(p) for p in m['p']])); gerar.png(f'{SAI}/{nome}.png',T)
    if brilho: assert B.any(); gerar.png(f'{SAI}/{nome}_brilho.png',B)
    else: assert not B.any(),nome
    print(nome,m['tam'],'caixas',conta(m)); return m
def todas(ps):
    for p in ps: yield p['n']; yield from todas(p['f'])
def pose(m):
    r={}
    def anda(p): r[p['n']]=[NUM(p['p']),NUM(p['r']),NUM(p.get('k',(1,1,1)))]; [anda(x) for x in p['f']]
    [anda(p) for p in m['p']]; return r
# ---- Zumbi Meio Derretido. De pé e andando: as poses aprovadas; os golpes, as de golpes_zumbi.CENAS
def embrulha(qual):
    m,T,B=ZF.montado(qual); pr=[p for p in m['p'] if p['n'].startswith('poca')]; so=[p for p in m['p'] if p not in pr]
    for p in so: p['p']=(p['p'][0],p['p'][1]-24,p['p'][2])
    m['p']=[P('zumbi',(0,0,0),(0,0,0),[],[P('queda',(0,24,0),(0,0,0),[],so),*pr])]; return m,T,B
Z=embrulha('parado'); zm=forma('zumbi',Z); Pz={n:pose(embrulha(n)[0]) for n in('parado','andando','andando2')}; z=GZ.zumbi
def tomada(n,i): return copy.deepcopy(dict(
    apanha=z(corpo=(-9,0,10),cab=(-6,0,10),bd=(-.2,.25,-1)),
    aviso=z(queda=-9,corpo=(-20,0,4),cab=(-26,0,4),bd=(-.25,-1,.10),be=((.40,-.85,.15),(.25,-.25,.6)),dedos=(.1,1,.25),perna=2),
    cai=z(queda=30,corpo=(66,0,3),cab=(30,0,6),bd=(-.30,.12,-1),be=((.35,.30,-1),(.12,.85,-.7)),fios=(0,1,-.25),perna=-10),
    esparramado=GZ.esparramado(),
    derrete=z(corpo=(6,0,9),cab=(12,0,14),bd=(-.35,.9,-.5),k=(1.12,.62,1.12),sobe=-13,poca=False),
    sai=z(corpo=(8,0,6),cab=(-10,0,5),bd=(-.45,-.35,-1),k=(1.08,.92,1.08),sobe=-27,poca=False),
    levanta=z(corpo=(16,0,9),cab=(20,0,12),bd=(-.15,.55,-1)))[n])[i]
for n in('apanha','aviso','cai','esparramado','derrete','sai','levanta'):
    assert (tomada(n,1)==Z[1]).all(),'pintura mudou'; q=pose(tomada(n,0)); [q.setdefault(k,v) for k,v in Pz['parado'].items()]; Pz[n]=q
a,b=medidas(GZ.zumbi()[0]); c,d=medidas(Z[0]); print('parado x zumbi() dos golpes: diferença',np.abs(a-c).max().round(2),np.abs(b-d).max().round(2)); grava('zumbi_poses',Pz)
# ---- naco e poças
N=GZ.naco(rastro=True); forma('naco',N); grava('naco_poses',{f:pose(GZ.naco(fase=f,rastro=True)[0]) for f in GZ.FASE})
forma('poca_zumbi',GZ.poca(1,[(-9,-5,6),(7,4,5),(2,-12,4),(-14,8,3),(13,-7,3),(-2,11,3)],1))
J=IT.poca_jogador(1); forma('poca_jogador',J); q=pose(IT.poca_jogador(0)[0]); [q.setdefault(k,v) for k,v in pose(J[0]).items()]; grava('poca_jogador_poses',dict(parado=q,desliza=pose(J[0])))
# ---- Múmia: sai o 'lugar', que só a põe na cena
def solta(mTB): m,T,B=mTB; return dict(tam=m['tam'],p=m['p'][0]['f']),T,B
M=pronto('deserto_a',deserto.a()); forma('mumia',M); base=pose(M[0]); Pm=dict(parado=base); u=GM.mumia
for n,mm in dict(aviso=u(corpo=(-12,0,0),cab=(-2,0,4),bd=(-.45,-.55,.55),be=(.45,-.45,.6),pernas=(-12,14)),lanca=u(corpo=(20,0,0),cab=(4,0,4),bd=(.05,.0,-1),be=(-.05,.10,-1),pernas=(-24,22),fitas=False),
    segura=u(corpo=(12,0,0),bd=(.05,.12,-1),be=(-.05,.22,-1),pernas=(-10,12),fitas=False)).items():
    mm=solta(mm); assert (mm[1]==M[1]).all(); q=pose(mm[0]); [q.setdefault(k,v) for k,v in base.items()]; Pm[n]=q
grava('mumia_poses',Pm)
L=GM.lancadas(.45)
for p in L[0]['p']: p['p']=(p['p'][0],p['p'][1]+5,p['p'][2]+55)
forma('faixas_voando',L); forma('voltas',monta('voltas',dict(tam=(64,64),p=GM.voltas())))
# ---- Afogado: cada caixa que estufa vira uma peça com o eixo no próprio meio (no jogo só a peça tem escala); a boca é a do desenho, cortada na linha da boca
def peca(n,c,m=None): t=np.array(c['t'],float); return P(n,tuple(np.array(c['p'],float)+t/2),(0,0,0),[C(*(-t/2),*c['t'],m or c['m'],*c['e'])])
def afogado():
    m=W.f(); [c.__setitem__('m',f'k{i}') for i,c in enumerate(gerar.caixas(m['p']))]; corpo,pd,pe=m['p']; cab,bd,be=corpo['f']; o=cab['c'][0]['e']
    corpo['f']=[peca(f'{"barriga" if i in(1,2) else "tronco"}{i}',c) for i,c in enumerate(corpo['c'])]+[cab,bd,be]; corpo['c']=[]
    cima=[x for x in o if x[2]+x[4]<=9]; ln=[(x[0],x[1],x[2]-9,*x[3:]) for x in o if x[2]>=9]; bo=cab['c'][1]
    cab['c']=[C(-6,-11,-6.5,12,9,12,'cab_cima',*cima)]
    cab['f']=[P('goela',(0,-2.2,0),(0,0,0),[C(-5,0,-5.5,10,8,10,'goela')]),peca('bochecha',bo),peca('boch_d',C(-8,-5,-5.5,2,6,10,'boch_d')),peca('boch_e',C(6,-5,-5.5,2,6,10,'boch_e')),
        P('queixo',(0,-2,4.5),(0,0,0),[C(-6,0,-11,12,3,12,'cab_queixo',*ln),C(-5,-.2,-10,10,1,10,'goela')]),P('pingo',(1.5,3.3,-4.8),(0,0,0),[C(-1.5,0,-1,3,5,1,'liq1'),C(-4,0,-1,2,3,1,'liq2')])]
    return m
A=monta('afogado_v3',afogado())
def do_desenho(cena):
    """as posições, giros e escalas de uma cena do desenho aprovado, nas peças do mod"""
    ps=cena['p']
    while acha(ps,'corpo') not in ps: ps=ps[0]['f']
    corpo,pd,pe=ps[:3]; cab=acha([corpo],'cabeca'); r=pose(A[0]); poe_=lambda n,p,g=(0,0,0),k=(1,1,1):r.__setitem__(n,[NUM(p),NUM(g),NUM(k)])
    for p in(corpo,pd,pe,cab,acha([corpo],'braco_d'),acha([corpo],'braco_e')): poe_(p['n'],p['p'],p['r'])
    for i,c in enumerate(corpo['c']): poe_(f'{"barriga" if i in(1,2) else "tronco"}{i}',np.array(c['p'],float)+np.array(c['t'],float)/2,k=c.get('k',(1,1,1)))
    Rc=gerar.rot(corpo['r'])@gerar.rot(cab['r']); qx=acha([cab],'queixo'); m2=lambda c:np.array(c['p'],float)+np.array(c['t'],float)/2
    if qx: poe_('queixo',qx['p'],qx['r']); poe_('goela',(0,-2.2,0),k=(1,cab['c'][1]['t'][1]/8,1)); [poe_(n,m2(c),k=c['k']) for n,c in zip(('boch_d','boch_e'),cab['c'][2:4])]
    else: poe_('goela',(0,-2.2,0),k=(1,.25,1)); poe_('bochecha',m2(cab['c'][1]),k=cab['c'][1].get('k',(1,1,1)))
    poe_('pingo',np.array([0,1.5,-7.])+Rc.T@np.array([1.5,1.8,2.2]),euler(Rc.T)); return r
st=AI.st; F=dict((l[0],e) for l,e in AI.FASES); V=lambda e:do_desenho(AI.cena(dict(e,jato=None,poca=0),gente=False,desloca=0)[0]); G=lambda e,**q:do_desenho(GB.afogado(e,**q)[0])
Pa=dict(parado=V(st()),estufa=V(F['1']),bote=V(F['2']),jato=V(F['3']),murcho=V(dict(F['4'],inf=-2.3)),encolhe=G(st(inc=24,cab=-2,inf=-2.2,boch=1,bracos=1,passo=.4),quadril=-6,barriga=-7),bate=G(st(inc=-24,cab=-6,inf=.9,bracos=.75,passo=.9),quadril=7,barriga=6),volta=G(st(inc=-10,cab=4,inf=.35,bracos=.35,passo=.5),quadril=2,barriga=1))
nad=W.f('nadando'); q=copy.deepcopy(Pa['parado'])
for p in(nad['p'][0],*nad['p'][0]['f'],*nad['p'][1:]): q[p['n']][:2]=[NUM(p['p']),NUM(p['r'])]
for n in('corpo','perna_d','perna_e'): q[n][0][2]-=4
Pa['nadando']=q; a0=Pa['parado']
for p in list(gerar_ps:=A[0]['p'])+gerar_ps[0]['f']:                   # a forma já nasce na pose de pé
    if p['n'] in a0: p['p'],p['r']=tuple(a0[p['n']][0]),tuple(a0[p['n']][1])
forma('afogado',A,True); grava('afogado_poses',Pa)
d=lambda n,s,m:P(n,(0,0,0),(0,0,0),[C(-s[0]/2,-s[1]/2,-s[2]/2,*s,m)])
forma('gotas',monta('gotas',dict(tam=(64,32),p=[d('liq0',(4,4,4),'liq0'),d('liq1',(3,3,3),'liq1'),d('liq2',(3,3,3),'liq2'),d('liq3',(2,2,2),'liq3'),d('folha',(1,5,2),'folha'),d('bolha',(2,2,2),'bolha')])))
forma('poca_vomito',monta('poca_vomito',dict(tam=(256,64),p=[P('poca',(0,23.2,0),(0,0,0),[C(-24,0,-24,48,1,48,'poca')])]+[P(f'bp{j}',(x,22.4,z),(0,j*31,0),[C(-1,0,-1,2+j%2,1,2+j%2,'bolha')] if j%2 else [C(-3,0,-1,6,1,2,'folha')]) for j,(x,z) in enumerate(((-13,6),(9,-12),(14,9),(-6,-15),(3,14)))])))
for n,i in(('gosma_de_zumbi','gosma_a'),('bucho_de_afogado','bucho_c'),('faixa_da_mumia','faixa_a')): gerar.png(f'{SAI}/icone_{n}.png',IT.ICONE[i])
