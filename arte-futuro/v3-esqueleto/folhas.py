#!/usr/bin/env python3
"""Uso: export VENV=<venv com numpy>; source ambiente.sh; $PY folhas.py. Refaz todas as imagens desta pasta."""
from comum import *
import esqueleto as E_
assert os.path.basename(AQUI)=='v3-esqueleto',AQUI
NOME=dict(a='A, Braço-Arco',b='B, Corpo de Arco',c='C, Crânio Pesado'); f=lambda m,y,E:foto(m,y,E,1800)
def comum_(y,E): i,_=desenho.foto(desenho.m('skeleton',SK),y,esc=E,L=1800,pitch=10); return i,(abs(i-FUNDO).max(-1)>1)
SK=E_.SK; alt=lambda ims:int(max(np.ptp(np.where(k)[0]) for _,k in ims))+82; L_=lambda i,l:(i,l,alt(i))
P_={v:pronto('esq_'+v,getattr(E_,v)()) for v in 'abc'}; A_={v:pronto('esq_at_'+v,getattr(E_,v)('ataque')) for v in 'abc'}
for v in 'abc': a,b=medidas(P_[v][0]); print(v,conta(P_[v][0]),'peças; blocos',np.round((b-a)/16,1))
salva(AQUI+'/esqueleto-3-versoes.png',[L_([comum_(y,7)]+[f(P_[v],y,7) for v in 'abc'],['comum']+[NOME[v] if y==0 else v.upper()+': '+t for v in 'abc']) for y,t in((0,'frente'),(35,'3/4'),(90,'lado'),(205,'costas'))])
V_=dict(a=-40,b=40,c=40)
salva(AQUI+'/esqueleto-poses.png',[L_([f(P_[v],V_[v],7),f(A_[v],V_[v],7),f(A_[v],90 if v!='a' else -90,7)],[NOME[v]+': parado','atirando','atirando, de lado']) for v in 'abc'])
# aprovados ao lado: cada pasta tem o seu comum.py com o mesmo desenhista
sys.path+=[AQUI+'/../v3-zumbi']
import comum; comum.AQUI=AQUI+'/../v3-zumbi'                # afogado_inchado confere a pasta ao ser lido
import zumbi_final, afogado_inchado, deserto
comum.AQUI=AQUI
ap=[('Zumbi',zumbi_final.montado()),('Afogado',afogado_inchado.BASE),('Múmia',pronto('deserto_a',deserto.a()))]
salva(AQUI+'/silhuetas.png',[L_([preta(comum_(y,4.6))]+[preta(f(P_[v],y,4.6)) for v in 'abc']+[preta(f(m,y,4.6)) for _,m in ap],['comum']+[v.upper()+': '+t for v in 'abc']+[n for n,_ in ap]) for y,t in((0,'frente'),(35,'3/4'),(90,'lado'))]+[L_([preta(f(A_[v],90,4.6)) for v in 'abc'],[v.upper()+' atirando' for v in 'abc'])])
salva(AQUI+'/ao-lado-dos-aprovados.png',[L_([f(P_[v],35,5) for v in 'abc']+[f(m,35,5) for _,m in ap],['A','B','C']+[n for n,_ in ap])])
