#!/usr/bin/env python3
"""Creeper mutante com pixels do tamanho original, corpo arqueado e patas abertas (25/12/2026). Formas nossas, nada tirado do Mutant Monsters. Uso: opcoes7.py <pasta>"""
from desenho import *
from opcoes4 import peca
N={}
def nome(k,leg):
    def d(f): N[k]=(f,leg); return f
    return d
_t=tex('creeper/creeper'); _c=_t[20:32,16:40]           # pele do corpo dele, 24x12
TX['pele']=np.concatenate([np.concatenate([_c,_c[::-1]],0)]*2+[np.concatenate([_c[::-1],_c],0)],1)[:, :64]
TX['pele']=np.concatenate([TX['pele']]*2,0)              # 64x48
_p=_t[20:26,0:16]; TX['pe']=np.concatenate([_p]*2,1)     # pata dele, com a sola preta
def caixa(w,h,d,p=(0,0,0),r=(0,0,0),i=0,ay=.5,tx='pele'):
    """caixa com 1 pixel da textura por unidade; i muda o pedaço da pele"""
    H,W=TX[tx].shape[:2]; q=[]
    for j,(t,f) in enumerate(cx('x',-w/2,-h*ay,-d/2,w,h,d)):
        a,b=[(w,h),(w,h),(d,h),(d,h),(w,d),(w,d)][j]; u0=(i*7+j*5)%max(1,int(W-a)); v0=(i*5+j*3)%max(1,int(H-b)) if tx=='pele' else (max(0,H-b) if j<4 else 0); b=min(b,H)
        uv=np.array([[u0+a,v0],[u0,v0],[u0,v0+b],[u0+a,v0+b]])/[W,H]; q.append((tx,np.concatenate([f[:,:3],uv],1)))
    return pc(p,r,q=q)
def coluna(p,segs,cab):
    """segs de baixo para cima: (largura, altura, fundura, quanto inclina); cab: (giro, recuo)"""
    raiz=atual=pc(p)
    for i,(w,h,d,r) in enumerate(segs):
        k=pc((0,0 if i==0 else -segs[i-1][1]+1.2,0),(r,0,0),1,caixa(w,h,d,i=i+1,ay=1)); poe(atual,k); atual=k
    e=cab[2] if len(cab)>2 else 1
    poe(atual,pc((0,-segs[-1][1]+1.5,cab[1]),(cab[0],0,0),e,peca('head',(1,1,1),(0,-6.4,-2.2)))); return raiz
def perna(x,y,z,yaw,partes,g,pe=(5,3,6),i=0):
    """partes: (comprimento, ângulo) a partir do quadril; a última desce até o chão"""
    o=pc((x,y,z),(0,yaw,0)); py=pz=0.
    for j,(l,a) in enumerate(partes):
        ra=np.radians(a)
        if l is None: l=(24-pe[1]+.6-y-py)/np.cos(ra)
        poe(o,pc((0,py,pz),(a,0,0),1,caixa(g[j],l+1.4,g[j],p=(0,-.7,0),i=i*3+j,ay=0))); py+=l*np.cos(ra); pz+=l*np.sin(ra)
    return poe(o,caixa(*pe,p=(0,24-pe[1]-y,pz-.7),ay=0,i=i,tx='pe'))
def quatro(t,x,y,zf,zt,yf,yt,partes,g,**k):
    for n,sx in enumerate((-1,1)): poe(t,perna(sx*x,y,zf,-sx*yf,partes,g,i=n,**k),perna(sx*x,y,zt,-sx*yt,partes,g,i=n+2,**k))
    return t
@nome('creeper_j','Creeper J: corpo arqueado, cabeça para a frente')
def _():
    t=pc((0,0,0),(0,0,0),2.3); poe(t,coluna((0,17,2),((8,6,7,-14),(9,6,7,16),(9,5,7,26),(6,4,5,20)),(-44,-.6)))
    return quatro(t,2.6,14.6,-.4,3.8,52,130,((6.5,-112),(None,-14)),(4,4))
@nome('creeper_k','Creeper K: pescoço erguido, como cobra armando o bote')
def _():
    t=pc((0,0,0),(0,0,0),2.2); poe(t,coluna((0,18,3),((9,6,9,-8),(8,6,7,-16),(7,6,6,14),(6,6,5,24),),(-10,-.4)))
    return quatro(t,2.8,15,-.6,4.6,48,132,((8,-106),(None,-10)),(4,4))
@nome('creeper_l','Creeper L: ombros largos, corcunda, cabeça baixa')
def _():
    t=pc((0,0,0),(0,0,0),2.3); poe(t,coluna((0,18,3),((8,6,7,4),(11,7,8,22),(8,4,6,30)),(-50,-1.4,1.12)))
    return quatro(t,2.8,14.6,0,4.4,50,130,((7,-118),(None,-8)),(4.4,4),pe=(5,3,6))
if __name__=='__main__':
    sai=sys.argv[1]
    for k,(f,l) in N.items(): linha(m('creeper','creeper/creeper'),f(),k,sai,vistas=(0,35,90,205),tam=1.4)
    folha(sai,'opcoes7-creeper.png',[(f'{sai}/{k}.png',N[k][1]) for k in N])
