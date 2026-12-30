#!/usr/bin/env python3
"""Desenha as poses que V3ZumbiTest gravou (build/v3_zumbi.json) com o desenhista das imagens aprovadas. Uso: source arte-futuro/v3-zumbi/ambiente.sh; $PY arte/ver_v3_zumbi.py <pasta de saída>. Só para conferir."""
import sys,os,json,math,subprocess
A=os.path.dirname(os.path.abspath(__file__)); V=A+'/../arte-futuro/v3-zumbi'; sys.path.insert(0,V); os.chdir(V); SAI=sys.argv[1]
from golpes_comum import *
import golpes_zumbi as GZ,golpes_mumia as GM,golpe_barrigada as GB
R=A+'/../src/main/resources/assets/maismutantes/'; P_=json.load(open(A+'/../build/v3_zumbi.json'))
def le(c,w,h): return np.frombuffer(subprocess.run(['convert',c,'-depth','8','rgba:-'],capture_output=True,check=True).stdout,np.uint8).reshape(h,w,4).astype(float)
def peca(p,q):
    x=q[p['n']]; ve=x[9]; return dict(n=p['n'],p=x[:3],r=[math.degrees(v) for v in x[3:6]],k=x[6:9],c=[dict(uv=c[:2],p=c[2:5],t=c[5:8],m='x') for c in p['c']] if ve else [],f=[peca(f,q) for f in p['f']] if ve else [])
def bicho(b,n):
    j=json.load(open(R+f'modelos/{b}.json')); T=le(R+f'textures/entity/{b}.png',j['largura'],j['altura']); return dict(p=[peca(p,P_[b][n]) for p in j['pecas']],tam=(j['largura'],j['altura'])),T,np.zeros_like(T)
def cena(b,n): return junta(bicho(b,n),bicho('poca_zumbi',n)) if b=='zumbi' and n in P_['poca_zumbi'] else bicho(b,n)
for b in('zumbi','afogado','mumia'):
    L=[]
    ns=list(P_[b])
    for i in range(0,len(ns),4):
        g=ns[i:i+4]; ims=[]; ls=[]
        for n in g: ims+=[foto_chao(cena(b,n),35,4),foto_chao(cena(b,n),90,4)]; ls+=[n,'']
        L.append(linha(ims,ls))
    salva(f'{SAI}/zb-{b}.png',L)
salva(f'{SAI}/zb-pecas.png',[linha([foto_chao(bicho(b,n),40,7,chao=False,pitch=20) for n in P_[b]],[b+' '+n for n in P_[b]]) for b in('naco','poca_jogador','faixas_voando','voltas')])
f=lambda m,y:foto_chao(m,y,4)
salva(f'{SAI}/zb-aprovado-e-mod.png',[linha([f(m,60),f(cena(b,n),60)],['aprovado','no mod '+n]) for m,b,n in(
    (GZ.zumbi(),'zumbi','parado'),(GZ.zumbi(queda=30,corpo=(66,0,3),cab=(30,0,6),bd=(-.30,.12,-1),be=((.35,.30,-1),(.12,.85,-.7)),fios=(0,1,-.25),perna=-10),'zumbi','cai'),
    (GM.mumia(),'mumia','parado'),(GM.mumia(corpo=(20,0,0),cab=(4,0,4),bd=(.05,.0,-1),be=(-.05,.10,-1),pernas=(-24,22),fitas=False),'mumia','lanca'),(GB.afogado(AI.st()),'afogado','parado'))])
