#!/usr/bin/env python3
"""Desenha as poses que V3Test gravou (build/v3.json) com o mesmo desenhista das imagens aprovadas. Uso: source arte-futuro/v3-axolote-morcego/ambiente.sh; $PY arte/ver_v3.py <pasta de saída>. Só para conferir."""
import sys,os,json,math
A=os.path.dirname(os.path.abspath(__file__)); V=A+'/../arte-futuro/v3-axolote-morcego'; sys.path.insert(0,V); os.chdir(V)
from comum import *
import subprocess
def le(c,w,h): return np.frombuffer(subprocess.run(['convert',c,'-depth','8','rgba:-'],capture_output=True,check=True).stdout,np.uint8).reshape(h,w,4).astype(float)
P=json.load(open(A+'/../build/v3.json')); R=A+'/../src/main/resources/assets/maismutantes/'; SAI=sys.argv[1]
def peca(p,q): x=q[p['n']]; return dict(n=p['n'],p=x[:3],r=[math.degrees(v) for v in x[3:]],c=[dict(uv=c[:2],p=c[2:5],t=c[5:8],m='x') for c in p['c']],f=[peca(f,q) for f in p['f']])
def imagem(b,q,yaw,esc=7,pitch=10,pele=None):
    j=json.load(open(R+f'modelos/{b}.json')); T=le(R+f'textures/entity/{pele or {'axolote':'axolote_rosa'}.get(b,b)}.png',j['largura'],j['altura']); B=np.zeros_like(T)
    m=dict(p=[peca(p,q) for p in j['pecas']],tam=(j['largura'],j['altura'])); return foto((m,T,B),yaw,esc,1100,pitch)
for b in ('axolote','morcego'):
    linhas=[]
    for n,q in P[b].items(): ims=[imagem(b,q,y,6 if b=='axolote' else 5) for y in(0,35,90,205)]; linhas.append((ims,[n,'3/4','lado','costas'],int(max(np.ptp(np.where(k)[0]) for _,k in ims)+80)))
    k=(len(linhas)+1)//2
    for i in range(0,len(linhas),4): salva(f'{SAI}/v3-{b}-{i//4+1}.png',linhas[i:i+4])
# ao lado do desenho aprovado, na mesma escala
import axolote,axolote_bc,morcego
axolote.usa('rosa'); f=lambda m,y,e:foto(m,y,e,1100)
ap=pronto('axolote_c',axolote_bc.modelo_c()); L=[([f(ap,y,6) for y in(35,90)]+[imagem('axolote',P['axolote']['parado'],y,6) for y in(35,90)],['aprovado','aprovado','no mod','no mod'],420)]
for n,q in(('chao','parado'),('voo','voo'),('pendurado','pendurado')):
    ap=pronto('morcego_'+n,morcego.modelo(n)); ims=[f(ap,0,4),f(ap,35,4)]+[imagem('morcego',P['morcego'][q],y,4) for y in(0,35)]; L.append((ims,['aprovado '+n,'aprovado','no mod '+q,'no mod'],int(max(np.ptp(np.where(k)[0]) for _,k in ims)+80)))
salva(f'{SAI}/v3-aprovado-e-mod.png',L)
