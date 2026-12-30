#!/usr/bin/env python3
"""Uso: source ambiente.sh; $PY exporta.py. Leva os desenhos APROVADOS (Axolote C e Morcego A) para pronto/, no formato do mod, sem mudar forma nem pintura.
Uma só diferença, pedida: na pose do chão do Morcego, os braços descem um pouco até as mãos tocarem o chão. arte/v3.py copia pronto/ para o mod."""
from comum import *
import axolote,axolote_bc,morcego,filecmp
sys.path.insert(0,AQUI+'/../../arte'); from itens import novo,traco,elipse,pts,fim
SAI=AQUI+'/pronto'; os.makedirs(SAI,exist_ok=True); NUM=lambda v:[round(float(x),4) for x in v]
def grava(c,o): json.dump(o,open(f'{SAI}/{c}','w'),separators=(',',':'))
import json
def forma(nome,m):
    """o json e as pinturas que o desenhista já gera (gerar.monta), lidos da pasta provisória, com os ângulos já arredondados"""
    _,T,B=monta(nome,m); assenta(m); js=lambda p: dict(n=p['n'],p=NUM(p['p']),r=NUM(p['r']),c=[[*c['uv'],*NUM(c['p']),*c['t']] for c in p['c']],f=[js(x) for x in p['f']])
    return dict(largura=m['tam'][0],altura=m['tam'][1],pecas=[js(p) for p in m['p']]),T,B
def poses(m):
    r={}
    def anda(p): r[p['n']]=[NUM(p['p']),NUM(p['r'])]; [anda(x) for x in p['f']]
    [anda(p) for p in m['p']]; return r
def ponto_baixo(m,comeco):
    def anda(ps,R,t):
        for p in ps:
            t2=t+R@np.array(p['p'],float); R2=R@gerar.rot(p['r'])
            for c in p['c']:
                x,y,z=c['p']; w,h,d=c['t']; yield p['n'],max((t2+R2@np.array([x+i*w,y+j*h,z+k*d]))[1] for i in(0,1) for j in(0,1) for k in(0,1))
            yield from anda(p['f'],R2,t2)
    return max(y for n,y in anda(m['p'],np.eye(3),np.zeros(3)) if n.startswith(comeco))
# ---- Axolote: a mesma forma nas cinco cores, na ordem dos números do jogo
antes=None
for cor_ in('rosa','marrom','dourado','ciano','azul'):
    axolote.usa(cor_); j,T,B=forma('axolote_mutante_c',axolote_bc.modelo_c()); assert antes in(None,j),'a forma mudou com a cor'; antes=j; gerar.png(f'{SAI}/axolote_{cor_}.png',T); assert not B.any()
grava('axolote.json',j)
# ---- Morcego: uma forma e três poses
def desce(m,g):
    """gira os ombros g graus para baixo, dos dois lados"""
    for p in m['p'][0]['f']:
        if p['n'].startswith('braco'):
            Rc=gerar.rot(m['p'][0]['r']); s=1 if p['n'].endswith('_e') else -1; p['r']=euler(Rc.T@gerar.rot((0,0,s*g))@Rc@gerar.rot(p['r']))
    return m
def chao(g): m=desce(morcego.modelo('chao'),g); monta('t',m); assenta(m); return m
a,b=0,25.
for _ in range(30):
    c=(a+b)/2; m=chao(c); d=ponto_baixo(m,('antebraco','mao'))-ponto_baixo(m,('perna',)); a,b=(c,b) if d<0 else (a,c)
print('ombros descem',round(a,2),'graus; mão',ponto_baixo(chao(a),('antebraco','mao')),'pé',ponto_baixo(chao(a),('perna',)),'antes',ponto_baixo(chao(0),('antebraco','mao')))
j,T,B=forma('morcego_mutante',desce(morcego.modelo('chao'),a)); grava('morcego.json',j); gerar.png(f'{SAI}/morcego.png',T); gerar.png(f'{SAI}/morcego_brilho.png',B)
P={'chao':poses(chao(a))}
for n in('voo','pendurado'):
    m=morcego.modelo(n); x,T2,_=forma('morcego_mutante',m); assert (T2==T).all(),'pintura mudou com a pose'; P[n]=poses(m); lo,hi=medidas(m); print(n,'de',lo.round(1),'a',hi.round(1))
grava('morcego_poses.json',P)
# ---- ícones, no mesmo traço dos outros (arte/itens.py)
I={}
a=novo(); traco(a,[(3,13),(6,9),(8,6.5),(11,3)],'#b8477a',(1.5,.9)); [traco(a,[p,q],'#e8688c',(1.05,.6)) for p,q in(((5,10),(2,7)),((7,8),(4,4)),((9,5.5),(7.5,2)),((6,10),(9.5,12)),((8,7.5),(12,9.5)),((10,5),(13.5,6)))]
pts(a,'#ffc2d4',(2,7),(4,4),(7,2),(9,12),(12,9),(13,6),(11,3)); pts(a,'#fff2f7',(5,9),(8,6)); I['branquia']=a
a=novo(); traco(a,[(5,13),(6,8),(9,3.5)],'#3d3226',(2.9,1.7)); traco(a,[(5.4,12),(6.4,8),(8.6,4.5)],'#8f6b4b',(1.6,.8)); pts(a,'#765639',(5,11),(6,11),(6,8),(7,8),(8,5))
pts(a,'#8ff0ea',(10,6),(11,7),(11,8),(11,9),(10,10)); pts(a,'#4fc4cc',(12,4),(13,5),(14,7),(14,8),(14,9),(13,11),(12,12)); I['sonar']=a
gr=[]
for n,a in I.items(): b=fim(a,n); gerar.png(f'{SAI}/icone_{n}.png',b); gr.append(np.kron(b[...,:3]*(b[...,3:]/255)+139*(1-b[...,3:]/255),np.ones((16,16,1))))
desenho.png(AQUI+'/icones-v3.png',np.concatenate(gr,1))
