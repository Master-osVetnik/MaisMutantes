"""Desenhista dos zumbis: formas do zero e pele refeita com os pixels das texturas do Minecraft, lidas do jogo na hora (nada é copiado).
Material (texto): tipo:textura[:região][~ajuste...]
 p: pele de um bicho, na medida da caixa: respeita onde fica cada coisa, mas com pixels do tamanho normal (nada esticado)
 b: bloco, 1 pixel por pixel   n: bloco com borda, borda mantida e miolo repetido   s: só as cores, em manchinhas
 c: corrente deitada em volta   v: corrente em pé   x: faixas de múmia   tira: pano solto, com a ponta rasgada
 ajustes: ~topo tampa igual ao lado  ~calmo menos contraste  ~fer ferrugem  ~barraN barra rasgada de N pixels  ~luzN clareia/escurece"""
import sys,os,io
_A=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True; sys.path.insert(0,_A+'/../estilo')
from base import *
from modelos import espelha
AQUI=_A                                            # base.py também tem um AQUI: aqui vale esta pasta
hexa=lambda c:'#%02x%02x%02x'%tuple(int(v) for v in c[:3])
T_=desenho.TX
def _le(n,cam):
    import subprocess,struct
    d=desenho.JAR.read('assets/minecraft/textures/'+cam+'.png'); w,h=struct.unpack('>II',d[16:24]); r=subprocess.run(['convert','png:-','-depth','8','rgba:-'],input=d,capture_output=True).stdout
    T_[n]=np.frombuffer(r,np.uint8).reshape(h,w,4).astype(float).copy()
_le('ferro','models/armor/iron_layer_1'); _le('ferro2','models/armor/iron_layer_2')
def _sem_olhos():
    z=desenho.tex('zombie/zombie').copy(); z[12,[9,10,13,14],:3]=cor('#698756'); T_['zumbi']=z
    k=desenho.tex('zombie/husk').copy(); k[12,[9,10,13,14],:3]=cor('#6a5d4a'); T_['deserto']=k
    a=desenho.tex('zombie/drowned').copy(); o=desenho.tex('zombie/drowned_outer_layer'); m=o[...,3]>100; a[m]=o[m]
    a[11:16,8:16]=np.where((a[11:16,8:16,2:3]>a[11:16,8:16,0:1]+60),np.append(cor('#4d9280'),255),a[11:16,8:16]); T_['afogado']=a
_sem_olhos()
def pega(n): return T_[n] if n in T_ else desenho.tex(n if '/' in n else 'i:'+n[1:] if n[0]=='@' else 'b:'+n)   # @ = figura de item
def tremor(r,w,h,rng,q=.38):
    """refaz a região r no tamanho w x h: cada pixel novo vem do lugar equivalente, com um tremor pequeno"""
    H,W=r.shape[:2]; a=np.zeros((h,w,4)); qx=q if w>W else .0; qy=q if h>H else .0
    for y in range(h):
        for x in range(w): a[y,x]=r[min(H-1,max(0,int((y+.5)/h*H+rng.uniform(-qy,qy)))),min(W-1,max(0,int((x+.5)/w*W+rng.uniform(-qx,qx))))]
    return a
def _mat(mat,face,w,h,rng):
    base,*aj=mat.split('~'); t,*r=base.split(':'); a=np.zeros((h,w,4)); yy,xx=np.mgrid[0:h,0:w]; L=gerar.LUZ[face]**.55
    if t=='p':
        T=pega(r[0]); u,v,l,al,p=map(int,r[1].split(',')); f='tras' if 'topo' in aj and face in('cima','baixo') else face
        x,y,W,H=ret(f,u,v,l,al,p)
        if len(r)>2 and f not in('cima','baixo'): i,j=map(int,r[2].split(',')); y+=i; H=j-i
        a=tremor(T[y:y+H,x:x+W],w,h,rng)
    elif t=='b':
        T=pega(r[0]); T=T[:T.shape[1]]; H,W=T.shape[:2]; d=(0 if face in('frente','tras') else 5); a=T[yy%H,(xx+d)%W].copy()
        if a[...,3].min()<100 and r[0].endswith('_top') is False: a[...,3]=255
    elif t=='n':
        T=pega(r[0]); T=T[:T.shape[1]]; H,W=T.shape[:2]; ix=lambda n,N:np.array([i if i<min(2,n//2) else N-(n-i) if i>=n-min(2,n//2) else 2+(i-2)%(N-4) for i in range(n)]); a=T[ix(h,H)][:,ix(w,W)].copy()
    elif t=='s':
        T=pega(r[0]); ps=T[T[...,3]>100][:,:3]; m=np.zeros((h,w,3))+ps[rng.randrange(len(ps))]
        for y in range(0,h):
            x=0
            while x<w: k=rng.randrange(1,4); m[y:y+rng.randrange(1,3),x:x+k]=ps[rng.randrange(len(ps))]; x+=k
        a[...,:3]=m; a[...,3]=255
    elif t in('c','v'):
        T=pega('chain')[:,:6]
        if t=='c' and face not in('cima','baixo'): q=xx%16; a=T[q,np.minimum(yy,2)].copy()
        if t=='v' and face in('frente','tras','dir','esq') and w: a=T[yy%16,np.minimum(xx,2)+(3 if face in('dir','esq') else 0)].copy()
    elif t in('x','tira'):
        T=pega('white_wool'); m=T[yy%16,xx%16,:3]*cor('#dcc692')/255*1.04
        if t=='x' and face not in('cima','baixo'):
            o=int(sum(map(ord,mat[2:]))); k=yy+(xx+{'frente':0,'dir':5,'tras':3,'esq':7}[face])//7*(1 if (h+o)%2 else -1); f=k%5; m[f==0]*=.74; m[f==1]*=1.06; q=(yy-(xx//4)*2+3)%17; m[q==0]*=.80      # voltas de faixa, quase deitadas, e algumas cruzando
        if t=='tira': m[(xx==0)|(xx==w-1)]*=.86
        a[...,:3]=m; a[...,3]=255
        if t=='tira':
            for x in range(w): a[max(0,h-rng.randrange(0,5)):,x,3]=0
    if not a.size: return a
    for j in aj:
        if j.startswith('fer'):                    # ferrugem em manchas, mais embaixo
            for _ in range(max(1,w*h//45)):
                x,y=rng.randrange(w),int(h*rng.random()**.7); k=cor(('#8a5a3c','#75482f','#a06a45')[rng.randrange(3)])
                for dy in range(rng.randrange(1,4)): x0=max(0,x+rng.randrange(-1,2)); l=rng.randrange(1,4); q=a[min(h-1,y+dy),x0:x0+l]; q[...,:3]=q[...,:3]*.35+k*.65
        elif j=='calmo': a[...,:3]=a[...,:3]*.4+a[...,:3].reshape(-1,3).mean(0)*.6
        elif j.startswith('luz'): a[...,:3]*=float(j[3:])
        elif j.startswith('barra') and face not in('cima','baixo'):
            n=int(j[5:]); y=rng.randrange(0,n)
            for x in range(w):
                if x%2==0: y=min(n,max(0,y+rng.randrange(-2,3)))
                if y: a[h-y:,x,3]=0
        elif j.startswith('barra') and face=='baixo': a[...,3]=0
        elif j.startswith('vazio') and face==j[5:]: a[...,3]=0
    if t in('p','x') and w>3 and h>3 and face not in('cima','baixo'): a[...,:3]*=np.where((xx==0)|(xx==w-1),.92,1)[...,None]
    a[...,:3]=np.clip(a[...,:3]*L*(1+np.array([[rng.uniform(-.02,.02) for _ in range(w)] for _ in range(h)])[...,None]),0,255); return a
DESENHO={}                                         # materiais próprios: nome -> função(face,w,h,rng)
_ant=gerar.pinta
def _pinta(mat,face,w,h,rng):
    if not w*h: return np.zeros((h,w,4))
    if mat in DESENHO: return DESENHO[mat](face,w,h,rng)
    return _mat(mat,face,w,h,rng) if ':' in mat else _ant(mat,face,w,h,rng)
gerar.pinta=_pinta; ret=gerar.ret
# ---- pose
uni=lambda v:np.array(v,float)/np.linalg.norm(v)
def euler(R): return tuple(float(np.degrees(v)) for v in(np.arctan2(R[2,1],R[2,2]),-np.arcsin(np.clip(R[2,0],-1,1)),np.arctan2(R[1,0],R[0,0])))
def eixo(d,frente=(0,0,-1)):
    """matriz da peça que cresce (y do modelo) para a direção d, com a frente dela virada para 'frente'"""
    y=uni(d); z=-np.array(frente,float); z=uni(z-y*(z@y)); return np.stack([np.cross(y,z),y,z],1)
rel=lambda pai,R: euler(pai.T@R)
I=np.eye(3)
def mao(n,ombro,pai,d,w,h,p,mat,frente=(0,0,-1),coto=3,filhos=lambda R:[]):
    """braço inteiro (como no jogo) que aponta para d; filhos(R) recebe a direção do braço e nasce na mão"""
    R=eixo(d,frente); return P(n,ombro,rel(pai,R),[C(-w/2,-coto,-p/2,w,h,p,mat)] if isinstance(mat,str) else mat,[P(n+'_mao',(0,h-coto-3,0),(0,0,0),[],filhos(R))])
def perna(n,x,y,z,rot,w,h,p,mat,*extra): return P(n,(x,y,z),rot,[C(-w/2,0,-p/2,w,h,p,mat),*extra])
OLHO='#1a1a1a'
def rosto(tipo,w,h):
    """olhos do bicho do jogo, no lugar equivalente do rosto w x h"""
    X=lambda a:round(a*w/8); Y=lambda a:round(a*h/8)
    if tipo!='afogado': return [('frente',X(a),Y(4),max(3,X(a+2)-X(a)),max(2,Y(5)-Y(4)),OLHO) for a in(1,5)]
    r=[]
    for a,b,y,c in((1,3,4,'#8ff1d7'),(5,7,4,'#8ff1d7'),(3,5,5,'#65e0dd'),(2,6,6,'#8ff1d7')): r.append(('frente',X(a),Y(y),X(b)-X(a),max(1,Y(y+1)-Y(y)),c,'brilho'))
    return r
def tronco3(): pass
def corrente(n,p,r,l): return P(n,p,r,[],[P(n+'x',(0,0,0),(0,45,0),[C(-1.5,0,0,3,l,0,'v:chain')]),P(n+'y',(0,0,0),(0,-45,0),[C(-1.5,0,0,3,l,0,'v:chain')])])
def renomeia(ps,s):
    for p in ps: p['n']+=s; renomeia(p['f'],s)
    return ps
def medidas(m):
    P_=np.array([p for q in gerar.quads(m['p']) for p in(q[0],q[0]+q[1],q[0]+q[2],q[0]+q[1]+q[2])]); return P_.min(0),P_.max(0)
def conta(m): return len(list(gerar.caixas(m['p'])))
def pronto(nome,m):
    """pinta e assenta os pés no chão (y=24)"""
    r=monta(nome,m); d=24-medidas(dict(p=[p for p in m['p'] if p['n'].startswith('perna')]))[1][1]
    for p in m['p']: p['p']=(p['p'][0],p['p'][1]+d,p['p'][2])
    return r
ACESO['LUZ']=('#ffffff','#ffffff',255)

def salva(cam,linhas,letra=34,fundo=0):
    """como a do guia, com letras maiores. linhas: (figuras, legendas, altura)"""
    fs=[(*fila(i,a),l) for i,l,a in linhas]; W=max(f[0].shape[1] for f in fs); tudo=[]; tx=[]; y=0
    for f,ls,l in fs:
        s=(W-f.shape[1])//2; q=np.zeros((f.shape[0],W,3))+FUNDO; q[:,s:s+f.shape[1]]=f; x=s
        for w,t in zip(ls,l): tx.append((x+w//2-W//2,y+12,t)); x+=w
        y+=f.shape[0]; tudo.append(q)
    desenho.png(cam,np.concatenate(tudo)); c=['convert',cam,'-font','DejaVu-Sans-Bold','-pointsize',str(letra),'-fill','white','-undercolor','#000000b0','-gravity','north']
    for x,y,t in tx:
        if t: c+=['-annotate',f'{x:+d}+{y}',f' {t} ']
    subprocess.run(c+[cam],check=True); return cam
