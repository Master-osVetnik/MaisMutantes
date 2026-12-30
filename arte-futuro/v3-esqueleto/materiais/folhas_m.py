#!/usr/bin/env python3
"""Uso (nesta pasta): export VENV=<venv com numpy>; source ../ambiente.sh; $PY folhas_m.py. Refaz todos os PNG daqui."""
from arcos import *
import esqueleto as E0
REC='E'; VS='DEFGH'; S_=1500
def f(m,y,E,S=S_): return foto(m,y,E,S)
A0=pronto('esq_a',E0.a()); P_={v:pronto_m('m'+v,arco(v)) for v in VS}; T_A={v:pronto_m('mt'+v,arco(v,'ataque')) for v in VS}; SK_=desenho.m('skeleton',E0.SK); JOG=desenho.m('player','player/wide/steve',.9375)
for v in VS:
    for n,m in(('parado',P_[v]),('atirando',T_A[v])): a,b=medidas(m[0]); print(v,n,conta(m[0]),'peças; blocos',np.round((b-a)/16,2),'topo',round((24-a[1])/16,2),'abaixo do pé',round(b[1]-24,1),'px')
def comum_(q,y,E): i,_=desenho.foto(q,y,esc=E,L=S_,pitch=10); return i,(abs(i-FUNDO).max(-1)>1)
TXT=[]
def fundo(tipo,W,H,hor):
    """dia: céu e grama; caverna: ardósia escura; claro: liso"""
    if tipo=='claro': return np.zeros((H,W,3))+np.array([226,230,226.])
    yy,xx=np.mgrid[0:H,0:W].astype(float); d=70/np.maximum(yy-hor,1); X=((xx-W/2)*d/6+4000).astype(int); Z=(d*60).astype(int); n=tipo=='caverna'
    t=desenho.tex('b:deepslate_top' if n else 'b:grass_block_top*79c05a')[Z%16,X%16,:3]
    if n: p=desenho.tex('b:deepslate')[(yy/6).astype(int)%16,(xx/6).astype(int)%16,:3]; return np.where((yy>hor+40)[...,None],t,p)*.30*np.array([.92,.96,1.1])
    return np.clip(np.where((yy>hor)[...,None],t,np.array([150,188,250.])+(yy/H*50)[...,None]),0,255)
def poe(im,q,y,x,pe,E,tipo):
    """q: figura nossa (m,T,B) ou modelo do jogo; x é o centro. Na caverna só o que tem luz própria não escurece"""
    nossa=isinstance(q,tuple); i,k=f(q,y,E) if nossa else comum_(q,y,E); fr=i.copy()
    if tipo=='caverna':
        fr=i*.42*np.array([.94,.97,1.08])
        if nossa: s,_=f((q[0],q[1],q[2]*0),y,E); ac=abs(i-s).max(-1)>1; fr[ac]=i[ac]
    ys,xs=np.where(k); a,b,c,d=ys.min(),ys.max()+1,xs.min(),xs.max()+1; X=int(x-(d-c)//2); Y=pe-(b-a); assert X>=0 and Y>=0 and X+d-c<=im.shape[1],(X,Y,d-c)
    im[Y:pe,X:X+d-c][k[a:b,c:d]]=fr[a:b,c:d][k[a:b,c:d]]
def lupa(q,y,E,W,H,tipo):
    """arco ampliado: recorte em volta do cotovelo, com o ombro e a metade de cima"""
    i,k=f(q,y,E,2400); fr=np.where(k[...,None],i,fundo(tipo,W,H,0)[0,0]); R=gerar.rot((10,0,0))@gerar.rot((0,y,0)); d=q[0]['p'][0]['p'][1]-2; c=R@(np.array([19.5,-13+d,-5])-np.array([0,2.,0])); X,Y=int(c[0]*E+1200),int(c[1]*E+1200); return fr[Y-H//2:Y+H//2,X-W//2:X+W//2]
def grava(n,im,txt,tam=20):
    desenho.png(AQUI_M+'/'+n,im); c=['convert',AQUI_M+'/'+n,'-font','DejaVu-Sans-Bold','-pointsize',str(tam),'-fill','white','-undercolor','#000000c0','-gravity','northwest']
    for x,y,t in txt: c+=['-annotate',f'+{int(x)}+{int(y)}',f' {t} ']
    subprocess.run(c+[AQUI_M+'/'+n],check=True)
if __name__=='__main__':
    CW=380; FIG=[('A original',A0)]+[(NOMES[v],P_[v]) for v in VS]; W=CW*len(FIG); lin=[]; tx=[]; y0=0
    def linha(H,hor,tipo,des,rot_,leg=None):
        global y0
        im=fundo(tipo,W,H,hor)
        for j,(n,q) in enumerate(FIG): des(im,j,q); tx.append((j*CW+12,y0+10,n if leg is None else leg)) if leg is None or j==0 else None
        if rot_: tx.append((12,y0+(H-32),rot_))
        lin.append(im); y0+=H
    linha(520,0,'claro',lambda im,j,q:poe(im,q,0,j*CW+CW//2,495,7,'claro'),'de frente, fundo claro')
    linha(520,130,'dia',lambda im,j,q:poe(im,q,-40,j*CW+CW//2,490,7,'dia'),'três quartos, de dia')
    linha(520,110,'caverna',lambda im,j,q:poe(im,q,-40,j*CW+CW//2,490,7,'caverna'),'três quartos, caverna escura (luz imitada)')
    def zoom(im,j,q): im[:,j*CW+4:(j+1)*CW-4]=lupa(q,-20,13,CW-8,im.shape[0],'claro')
    linha(560,0,'claro',zoom,'arco e emenda com o braço, ampliados')
    def esc(im,j,q):
        for o,x in((JOG,48),(SK_,122),(q,262)): poe(im,o,-25,j*CW+x,275,3.6,'dia')
    linha(300,90,'dia',esc,None,'escala: jogador, esqueleto comum e o mutante')
    linha(150,40,'dia',lambda im,j,q:[poe(im,o,-25,j*CW+x,135,1.3,'dia') for o,x in((SK_,120),(q,210))],None,'visto de longe, de dia (com o comum)')
    linha(150,30,'caverna',lambda im,j,q:[poe(im,o,-25,j*CW+x,135,1.3,'caverna') for o,x in((SK_,120),(q,210))],None,'visto de longe, na caverna')
    im=np.concatenate(lin); y=0
    for l in lin[:-1]: y+=l.shape[0]; im[y-2:y+2]=40
    grava('esqueleto-materiais.png',im,tx)
    # a recomendada, mirando
    m=P_[REC]; t=T_A[REC]; W=1720; a=[]; tx=[]
    for r,(tipo,hor) in enumerate((('dia',150),('caverna',120))):
        im=fundo(tipo,W,660,hor)
        for x,q,y,n in((230,m,-40,'parado'),(640,t,-40,'mirando'),(1080,t,-90,'mirando, de lado'),(1490,t,-8,'mirando em você')): poe(im,q,y,x,630,8,tipo); tx.append((x-150,r*660+10,(NOMES[REC]+': ' if x==230 else '')+n))
        a.append(im)
    grava('esqueleto-'+REC+'-mirando.png',np.concatenate(a),tx)
    a=[fundo('claro',460*5,560,0),fundo('caverna',460*5,560,120)]
    for i,tipo in enumerate(('claro','caverna')):
        for j,v in enumerate(VS): poe(a[i],T_A[v],-90,j*460+230,535,7,tipo)
    grava('todas-mirando.png',np.concatenate(a),[(j*460+12,10,NOMES[v]) for j,v in enumerate(VS)])
    for v in VS:                                   # soltas, com fundo transparente
        for n,q in(('parado',P_[v]),('mirando',T_A[v])):
            i,k=f(q,-40,8); ys,xs=np.where(k); q4=np.dstack([i,k*255.])[ys.min()-8:ys.max()+9,xs.min()-8:xs.max()+9]; gerar.png(f'{AQUI_M}/soltas/{v}-{n}.png',q4)
