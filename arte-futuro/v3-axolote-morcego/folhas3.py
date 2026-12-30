#!/usr/bin/env python3
"""Uso: source ambiente.sh; $PY folhas3.py. As 3 versões (A = a primeira proposta) de cada bicho, tudo gravado nesta pasta."""
from comum import *
import axolote,axolote_bc,morcego,morcego_bc
assert os.path.basename(AQUI)=='v3-axolote-morcego',AQUI
def com(nome,tx,yaw,E,s=1): i,_=desenho.foto(desenho.m(nome,tx,s),yaw,esc=E,L=1500,pitch=10); return i,(abs(i-FUNDO).max(-1)>1)
f=lambda m,y,E:foto(m,y,E,1500)
def alt(ims): return int(max(np.ptp(np.where(k)[0]) for _,k in ims))+82
def linha(ims,ls): return ims,ls,alt(ims)
def chao(m):
    """confere que são os pés (ou as mãos) que tocam o chão, e não a juba ou a membrana"""
    def anda(ps,R,t):
        for p in ps:
            t2=t+R@np.array(p['p'],float); R2=R@gerar.rot(p['r'])
            for c in p['c']: 
                x,y,z=c['p']; w,h,d=c['t']; yield max((t2+R2@np.array([x+i*w,y+j*h,z+k*d]))[1] for i in(0,1) for j in(0,1) for k in(0,1)),p['n'],c['m']
            yield from anda(p['f'],R2,t2)
    return [(round(float(a),1),b,c) for a,b,c in sorted(anda(m['p'],np.eye(3),np.zeros(3)),reverse=True) if b[:4] in('pern','ante','bran','mao_')][:8:2]
TX=axolote.usa('rosa')
AX={v:pronto('axolote_mutante'+s,g()) for v,s,g in(('A','',axolote.modelo),('B','_b',axolote_bc.modelo_b),('C','_c',axolote_bc.modelo_c))}
G=dict(A=morcego.modelo,B=morcego_bc.modelo_b,C=morcego_bc.modelo_c); nm=lambda v:'morcego_mutante'+('' if v=='A' else '_'+v.lower())
MO={v:pronto(nm(v),g()) for v,g in G.items()}; VO={v:pronto(nm(v),g('voo')) for v,g in G.items()}; PE={}
for v,g in G.items():
    q=g('pendurado'); monta('t',q); morcego.TETO=round(medidas(q)[0][1])-2; PE[v]=monta(nm(v),morcego.com_teto(g('pendurado')))
for n,D in(('axolote',AX),('morcego',MO),('morcego voando',VO)):
    for v,m in D.items(): a,b=medidas(m[0]); print(n,v,conta(m[0]),'caixas; blocos (largura, altura, comprimento)',np.round((b-a)/16,1),'' if 'voando' in n else chao(m[0]))
def versoes(arq,orig,D,E): salva(f'{AQUI}/{arq}',[linha([orig(y)]+[f(D[v],y,E) for v in 'ABC'],['comum']+[f'{v}: {l}' for v in 'ABC']) for y,l in((0,'frente'),(35,'3/4'),(90,'lado'),(205,'costas'))])
oa=lambda y,E=8:com('axolotl',TX,y,E); ob=lambda y,E=8:com('bat','bat',y,E,.35)
versoes('axolote-3-versoes.png',oa,AX,8); versoes('morcego-3-versoes.png',ob,MO,8)
salva(f'{AQUI}/morcego-bc-poses.png',[linha([f(VO[v],y,6) for y in(0,35)],[f'{v} voando: {l}' for l in('frente','3/4')]) for v in 'BC']+[linha([f(PE[v],y,6) for v in 'BC' for y in(0,30)],[f'{v} pendurado: {l}' for v in 'BC' for l in('frente','3/4')])])
salva(f'{AQUI}/silhuetas-3-versoes.png',[linha([preta(o(35,6))]+[preta(f(D[v],y,6)) for v in 'ABC' for y in(0,35)],['comum']+[f'{v}: {l}' for v in 'ABC' for l in('frente','3/4')]) for o,D in((oa,AX),(ob,MO))])
