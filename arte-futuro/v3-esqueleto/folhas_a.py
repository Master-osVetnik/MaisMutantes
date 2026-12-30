#!/usr/bin/env python3
"""Uso: export VENV=<venv com numpy>; source ambiente.sh; $PY folhas_a.py. Refaz esqueleto-A-*.png."""
from comum import *
import esqueleto as E0, esqueleto_a as EA
NOME={'1':'A1, Marfim','2':'A2, Braço Velho','3':'A3, Tutano Aceso'}; f=lambda m,y,E:foto(m,y,E,1800)
def comum_(y,E): i,_=desenho.foto(desenho.m('skeleton',E0.SK),y,esc=E,L=1800,pitch=10); return i,(abs(i-FUNDO).max(-1)>1)
L_=lambda i,l:(i,l,int(max(np.ptp(np.where(k)[0]) for _,k in i))+82)
P0=pronto('esq_a',E0.a()); P_={v:pronto('ea'+v,EA.a(v)) for v in '123'}; A_={v:pronto('eat'+v,EA.a(v,'ataque')) for v in '123'}
for v in '123':
    for m in(P_[v],A_[v]): a,b=medidas(m[0]); print(v,conta(m[0]),'peças; blocos',np.round((b-a)/16,2),'topo',round((24-a[1])/16,2),m[0]['tam'])
salva(AQUI+'/esqueleto-A-contraste.png',[L_([comum_(y,7),f(P0,y,7)]+[f(P_[v],y,7) for v in '123'],['comum','A anterior']+([NOME[v] for v in '123'] if y==0 else [f'A{v}: {t}' for v in '123'])) for y,t in((0,'frente'),(-40,'3/4'),(90,'lado'),(205,'costas'))])
salva(AQUI+'/esqueleto-A-poses.png',[L_([f(P_[v],-40,7),f(A_[v],-40,7),f(A_[v],-90,7)],[NOME[v]+': parado','atirando','atirando, de lado']) for v in '123'])
# fundos: chão em perspectiva com as texturas do jogo; na caverna a figura escurece, menos o que tem luz própria
def cena(noite,W,H,hor):
    yy,xx=np.mgrid[0:H,0:W].astype(float); d=70/np.maximum(yy-hor,1); X=((xx-W/2)*d/6+4000).astype(int); Z=(d*60).astype(int); im=np.zeros((H,W,3))
    te=desenho.tex('b:deepslate_top') if noite else desenho.tex('b:grass_block_top*79c05a'); q=te[Z%16,X%16,:3]
    if noite: p=desenho.tex('b:deepslate'); par_=p[((yy/6).astype(int))%16,((xx/6).astype(int))%16,:3]; im=np.where((yy>hor+40)[...,None],q,par_)*.34*np.array([.92,.96,1.1])
    else: im=np.where((yy>hor)[...,None],q*1.0,np.array([150,188,250.])+(yy/H*50)[...,None])
    return np.clip(im,0,255)
def poe_(im,m,y,x,pe,E,noite):
    i,k=f(m,y,E); fr=i.copy()
    if noite: s,_=f((m[0],m[1],m[2]*0),y,E); ac=(abs(i-s).max(-1)>1); fr=i*.42*np.array([.94,.97,1.08]); fr[ac]=i[ac]
    ys,xs=np.where(k); a,b,c,d=ys.min(),ys.max()+1,xs.min(),xs.max()+1; X=x-(d-c)//2; Y=pe-(b-a); r=im[Y:pe,X:X+d-c]
    yy,xx=np.mgrid[0:im.shape[0],0:im.shape[1]]; im[((xx-X-(d-c)*.42)/((d-c)*.36))**2+((yy-pe+8)/16)**2<1]*=.7
    r[k[a:b,c:d]]=fr[a:b,c:d][k[a:b,c:d]]
ls=[]
for noite in(0,1):
    W,H=1640,560; im=cena(noite,W,H,120)
    for j,m in enumerate((P0,P_['1'],P_['2'],P_['3'])): poe_(im,m,-35,220+j*400,520,7,noite)
    ls.append(im)
desenho.png(AQUI+'/esqueleto-A-fundos.png',np.concatenate(ls)); c=['convert',AQUI+'/esqueleto-A-fundos.png','-font','DejaVu-Sans-Bold','-pointsize','20','-fill','white','-undercolor','#000000b0','-gravity','northwest']
for r,t in enumerate(('grama, de dia','caverna escura')):
    for j,n in enumerate(('A anterior',*NOME.values())): c+=['-annotate',f'+{120+j*400}+{10+r*560}',f' {n}'+(f' ({t}) ' if j==0 else ' ')]
subprocess.run(c+[AQUI+'/esqueleto-A-fundos.png'],check=True)
