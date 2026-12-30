"""O que os dois bichos usam: cores lidas da textura do jogo, pele pintada em pixels normais e ajuda para dar pose.
Só desenho: nada vai para o mod. O desenhista é o de ../estilo/base.py (só lido, nada é gravado lá)."""
import sys,os
AQUI=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True; sys.path.insert(0,AQUI+'/../estilo')
from base import *
AQUI=os.path.dirname(os.path.abspath(__file__))        # base.py também tem um AQUI: aqui vale esta pasta
from modelos import espelha
hexa=lambda c:'#%02x%02x%02x'%tuple(int(v) for v in c[:3])
def ponto(t,y,x): return desenho.tex(t)[y,x,:3].copy()
PINTOR={}                                          # começo do nome do material: função(material,face,w,h,rng) -> imagem
_ant=gerar.pinta
def _pinta(mat,face,w,h,rng):
    f=PINTOR.get(mat.split('_')[0])
    if not f: return _ant(mat,face,w,h,rng)
    vira=mat.endswith('_R'); a=np.zeros((h,w,4))
    if not a.size: return a
    a=f(mat[:-2] if mat[-2:] in('_L','_R') else mat,face,w,h,rng); return a[:,::-1] if vira else a
gerar.pinta=_pinta
def tons(cs,t):
    """escolhe um dos tons pela posição t (0 a 1), em degraus, sem degradê liso"""
    i=np.clip((t*len(cs)).astype(int),0,len(cs)-1); return np.array(cs)[i]
def ruido(rng,w,h,q=.03): return 1+np.array([[rng.uniform(-q,q) for _ in range(w)] for _ in range(h)])[...,None]
def opaca(m,luz=1): a=np.zeros(m.shape[:2]+(4,)); a[...,:3]=np.clip(m*luz,0,255); a[...,3]=255; return a
def lado_d(p):
    """a mesma peça do outro lado; os materiais assimétricos (_L) viram _R"""
    q=espelha(p)
    def r(o):
        for c in o['c']: c['m']=c['m'][:-2]+'_R' if c['m'].endswith('_L') else c['m']
        for f in o['f']: r(f)
    r(q); return q
def dois(p): return [p,lado_d(p)]
uni=lambda v:np.array(v,float)/np.linalg.norm(v)
def euler(R): return tuple(float(np.degrees(v)) for v in(np.arctan2(R[2,1],R[2,2]),-np.arcsin(np.clip(R[2,0],-1,1)),np.arctan2(R[1,0],R[0,0])))
def base3(**k):
    """matriz pela direção de dois eixos do modelo: o primeiro manda, o segundo se ajeita"""
    (a,u),(b,v)=k.items(); i,j='xyz'.index(a),'xyz'.index(b); u=uni(u); v=np.array(v,float); v=uni(v-u*(u@v)); M=np.zeros((3,3)); M[:,i]=u; M[:,j]=v; l=3-i-j
    M[:,l]=np.cross(u,v)*(1 if (i,j) in((0,1),(1,2),(2,0)) else -1); return M
def rel(pai,R): return euler(pai.T@R)
def medidas(m):
    P=np.array([p for q in gerar.quads(m['p']) for p in(q[0],q[0]+q[1],q[0]+q[2],q[0]+q[1]+q[2])]); return P.min(0),P.max(0)
def conta(m): return len(list(gerar.caixas(m['p'])))
def assenta(m):
    """desce ou sobe o bicho até o ponto mais baixo tocar o chão (y=24)"""
    d=24-medidas(m)[1][1]
    for p in m['p']: p['p']=(p['p'][0],p['p'][1]+d,p['p'][2])
    return m
def pronto(nome,m): r=monta(nome,m); assenta(m); return r
def jogo(nome,tx,yaw,esc,S=1400,pitch=10): i,_=desenho.foto(desenho.m(nome,tx),yaw,esc=esc,L=S,pitch=pitch); return i,(abs(i-FUNDO).max(-1)>1)
