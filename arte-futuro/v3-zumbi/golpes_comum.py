"""Peças comuns às folhas de golpes: juntar bichos já aprovados sem repintar, jogador, faíscas e foto com chão.
Peça com 'k'=(x,y,z): escala da peça e dos filhos, igual a xScale/yScale/zScale do ModelPart. O chão fica em y=24; o que passa dele não aparece."""
from comum import *
import math,random
from comum import _le
import afogado_inchado as AI
assert os.path.basename(AQUI)=='v3-zumbi',AQUI
def _quads(ps,Rm=np.eye(3),t=np.zeros(3)):
    for p in ps:
        t2=t+Rm@np.array(p['p'],float); R2=Rm@gerar.rot(p['r'])@np.diag(np.array(p.get('k',(1,1,1)),float))
        yield from AI._quads([dict(p=(0,0,0),r=(0,0,0),c=p['c'],f=[])],R2,t2); yield from _quads(p['f'],R2,t2)
gerar.quads=_quads
def acha(ps,n):
    for p in ps:
        if p['n']==n: return p
        r=acha(p['f'],n)
        if r: return r
def junta(*ms):
    """põe vários bichos prontos (m,T,B) na mesma cena; as texturas ficam uma embaixo da outra, sem mudar um pixel"""
    W=max(m['tam'][0] for m,_,_ in ms); y=0; ps=[]; TT=[]; BB=[]
    for m,T,B in ms:
        for c in gerar.caixas(m['p']): c['uv']=(c['uv'][0],c['uv'][1]+y)
        e=lambda a:np.concatenate([a,np.zeros((a.shape[0],W-a.shape[1],4))],1); TT.append(e(T)); BB.append(e(B)); y+=T.shape[0]; ps+=m['p']
    return dict(tam=(W,y),p=ps),np.concatenate(TT),np.concatenate(BB)
def poe(mTB,pos=(0,0,0),yaw=0):
    m,T,B=mTB; return dict(tam=m['tam'],p=[P('lugar',pos,(0,yaw,0),[],m['p'])]),T,B
def foto_chao(mTB,yaw,esc=6,S=1500,pitch=10,chao=True):
    m,T,B=mTB; img=np.zeros((S,S,3))+FUNDO; zb=np.full((S,S),1e9); mk=np.zeros((S,S),bool); W=gerar.rot((pitch,0,0))@gerar.rot((0,yaw,0))
    for o,a,b,(tu,tv,tw,th) in gerar.quads(m['p']):
        oy,ay,by=o[1],a[1],b[1]; o=W@(o-np.array([0,2.,0])); a=W@a; b=W@b; n=np.cross(a,b); n=n/(np.linalg.norm(n)+1e-9); p=np.array([o,o+a,o+a+b,o+b])*esc+S/2
        x0,y0=np.maximum(np.floor(p[:,:2].min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(p[:,:2].max(0)).astype(int),S); det=a[0]*b[1]-a[1]*b[0]
        if x1<=x0 or y1<=y0 or abs(det)<1e-6 or not tw*th: continue
        yy,xx=np.mgrid[y0:y1,x0:x1]; px=(xx+.5-S/2)/esc-o[0]; py=(yy+.5-S/2)/esc-o[1]; s=(px*b[1]-py*b[0])/det; t=(a[0]*py-a[1]*px)/det; z=o[2]+s*a[2]+t*b[2]
        iy=tv+np.clip((t*th).astype(int),0,th-1); ix=tu+np.clip((s*tw).astype(int),0,tw-1); tx=T[iy,ix]; bx=B[iy,ix]; ok=(s>=0)&(s<1)&(t>=0)&(t<1)&(tx[...,3]>0)&(z<zb[y0:y1,x0:x1]-1e-6)
        if chao: ok&=oy+s*ay+t*by<=24.05
        luz=.72+.28*abs(n@np.array([.35,-.75,-.55])); c=np.where(bx[...,3:]>0,np.maximum(tx[...,:3],bx[...,:3]),tx[...,:3]*luz); img[y0:y1,x0:x1][ok]=c[ok]; mk[y0:y1,x0:x1][ok]=True; zb[y0:y1,x0:x1][ok]=z[ok]
    return img,mk
def larga(im,w):
    """garante largura mínima para a legenda caber"""
    i,k=im; k=k.copy(); y,x=np.where(k); c=int((x.min()+x.max())//2); k[y.max(),[max(0,c-w//2),min(k.shape[1]-1,c+w//2)]]=True; return i,k
def linha(ims,ls,folga=74): ims=[larga(i,int(len(l)*14.5)-20) for i,l in zip(ims,ls)]; return ims,ls,int(max(np.ptp(np.where(k)[0]) for _,k in ims))+folga
def titulo(t): i=np.zeros((60,1200,3))+FUNDO; k=np.zeros((60,1200),bool); k[30,[100,1100]]=True; return [(i,k)],[t],44
# ---- jogador
JB=dict(solto=((-14,0,8),(-14,0,-8)),alto=((-165,0,14),(-160,0,-14)),golpe=((-100,-20,0),(20,0,-8)),voa=((-120,0,50),(-95,0,-60)),junto=((0,0,0),(0,0,0)))
def jogador(z,x=0,yaw=180,r=(0,0,0),y=0,bracos='solto',pernas=(6,-6),extra=[],k=(1,1,1),cab=(0,0,0)):
    s='p:steve:'; d,e=JB[bracos]; bp=lambda n,X,Y,R,uv,c:P(n,(X,Y,0),R,[C(*c,s+uv)])
    eu=P('jogador',(0,-12,0),(0,0,0),[C(-4,0,-2,8,12,4,s+'16,16,8,12,4')],[P('j_cab',(0,0,0),cab,[C(-4,-8,-4,8,8,8,s+'0,0,8,8,8')]),bp('j_bd',-6,2,d,'40,16,4,12,4',(-2,-2,-2,4,12,4)),bp('j_be',6,2,e,'40,16,4,12,4',(-2,-2,-2,4,12,4)),bp('j_pd',-2,12,(pernas[0],0,0),'0,16,4,12,4',(-2,0,-2,4,12,4)),bp('j_pe',2,12,(pernas[1],0,0),'0,16,4,12,4',(-2,0,-2,4,12,4)),*extra])
    eu['k']=k; eu['p']=(0,-12*k[1]*1,0); return monta('jogador',dict(tam=(128,128),p=[P('j_lugar',(x,12-y+12*(1-k[1]),z),(0,yaw,0),[],[P('j_gira',(0,0,0),r,[],[eu])])]))
# ---- faíscas
_le('coracao','particle/heart')
def _cor(*cs): cs=[cor(c) for c in cs]; return lambda f,w,h,r:np.array([[(*cs[r.randrange(len(cs))],255) for _ in range(w)] for _ in range(h)]).reshape(h,w,4)
DESENHO['fumaca']=_cor('#e9e9e9','#d6d6d6','#f7f7f7'); DESENHO['faisca']=_cor('#fff6c8','#ffffff'); DESENHO['pingo_verde']=_cor('#7d9f63','#698756','#8fb372')
DESENHO['coracao']=lambda f,w,h,r:T_['coracao'][np.arange(h)*T_['coracao'].shape[0]//h][:,np.arange(w)*T_['coracao'].shape[1]//w].copy()
def pontos(nome,lista):
    """lista: (x,y,z,tamanho,material); cubinhos soltos"""
    r=random.Random(nome); return monta(nome,dict(tam=(64,64),p=[P(f'{nome}{i}',(x,y,z),(r.uniform(0,90),r.uniform(0,90),0),[C(-s/2,-s/2,-s/2,s,s,s,m)]) for i,(x,y,z,s,m) in enumerate(lista)]))
def estrela(x,y,z,r=9): return pontos('estrela',[(x+r*a*math.cos(i*1.047),y+r*a*math.sin(i*1.047),z+(i%2)*2-1,s,'faisca') for i in range(6) for a,s in((.45,3),(.95,2))])
def coracoes(ls,yaw=60): return monta('coracoes',dict(tam=(64,64),p=[P(f'co{i}',p,(0,-yaw,0),[C(-3.5,-3.5,0,7,7,0,'coracao')]) for i,p in enumerate(ls)]))
