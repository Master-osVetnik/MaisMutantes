#!/usr/bin/env python3
"""Gera texturas, modelos (json) e as fotos de conferência. Não abre o Minecraft. Uso: gerar.py <pasta das fotos>"""
import sys,os,json,math,zlib,struct,random
import numpy as np
AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQUI)
from modelos import M
RES=os.path.join(AQUI,'..','src/main/resources/assets/maismutantes')
def png(cam,a):
    os.makedirs(os.path.dirname(cam),exist_ok=True); h,w=a.shape[:2]
    bruto=b''.join(b'\0'+a[y].astype(np.uint8).tobytes() for y in range(h))
    ch=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(cam,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+ch(b'IDAT',zlib.compress(bruto,9))+ch(b'IEND',b''))
def cor(s): return np.array([int(s[i:i+2],16) for i in(1,3,5)],float)
# material: cor, variação, tipo, cor secundária
MAT={'vaca':('#4a3528',.10,'manchas','#e4ddd2'),'rosa':('#d99a94',.06,'liso',None),'osso':('#ded3b6',.07,'veios','#a8966f'),'focinho':('#c9a59a',.05,'liso',None),'pelo_escuro':('#2c1e17',.15,'pelo','#1b120d'),
'casco':('#35302e',.08,'liso',None),'pena':('#ece9e2',.05,'penas','#bdb7ab'),'pena_escura':('#b9b2a4',.06,'penas','#7d7568'),'crista':('#c22a22',.08,'liso',None),'bico':('#e0a02c',.07,'veios','#b0741a'),
'porco':('#dd9a96',.06,'musculo','#b86d6c'),'focinho_porco':('#c97f7c',.05,'liso',None),'espinho':('#5a3c36',.10,'veios','#33201d'),'la':('#e9e6df',.07,'la','#bcb6aa'),'pele_ovelha':('#b99a86',.06,'liso',None),
'chifre':('#8c7a5e',.07,'aneis','#5b4c37'),
'coelho':('#93755a',.09,'pelo','#6d543f'),'coelho_claro':('#cdb79c',.06,'pelo','#a8917a'),'dente':('#f2ecd9',.03,'liso',None),'abelha':('#e3a22e',.07,'pelo','#b87718'),'abelha_cara':('#c98a2a',.06,'liso',None),
'abelha_listra':('#e3a22e',.06,'listras','#33231a'),'preto':('#2a1f1c',.10,'liso',None),'asa_abelha':('#dfeef2',.04,'asa','#93aab3'),'cabra':('#cfc4b4',.07,'pelo','#a89a87'),'cabra_franja':('#e7dfd2',.06,'pelo','#b5a995'),
'cabra_perna':('#8c7d6c',.07,'pelo','#6b5d4e'),'lula':('#4c5f77',.09,'manchinhas','#7b3f63'),'tartaruga':('#4f9a48',.08,'escamas','#326b33'),'casco_t':('#3f7a3c',.08,'placas','#23481f'),'barriga_t':('#cdbf86',.06,'placas','#9c8d58'),
'espinho_casco':('#7c8b4a',.08,'veios','#4a5a26'),'manto':('#6a4532',.07,'dobras','#4a2e20'),'pele':('#bb8a72',.05,'musculo','#94634f'),'nariz':('#a8705b',.05,'liso',None),'bota':('#3b3b40',.07,'liso',None),
'aranha':('#3a302b',.14,'pelo','#1f1815'),'raposa':('#d9772b',.07,'pelo','#b4591a'),'raposa_branca':('#efe9e0',.04,'pelo','#cfc4b6'),'raposa_preta':('#33251f',.10,'pelo','#1d1411'),
'cavalo':('#3c3a44',.07,'musculo','#25232c'),'cavalo_perna':('#2a2831',.08,'liso',None),'crina_fogo':('#7c4dff',.10,'fogo','#d6c4ff'),'casco_roxo':('#5a3bb0',.08,'veios','#8a6bff')}
TRANSP={'asa_abelha'}
FACES=['dir','frente','esq','tras','cima','baixo']
LUZ=dict(cima=1.10,frente=1.0,dir=.93,esq=.93,tras=.90,baixo=.74)
H=lambda *c:[cor(x) for x in c]
def deg(cs,t): t=min(max(t,0),.999)*(len(cs)-1); i=int(t); return cs[i]*(1-(t-i))+cs[i+1]*(t-i)
def pinta_allay(mat,face,w,h):
    """Pele do Allay Mutante, imitando a do Allay do jogo: degradês em quadradinhos de 2 pixels."""
    a=np.zeros((h,w,4)); lado=face in('dir','esq')
    for y in range(h):
        for x in range(w):
            bx,by=(x//2*2+1)/w,(y//2*2+1)/h; j=((x//2*7+y//2*13)%5-2)*.012; al=255      # blocos de 2 px, como a textura original ampliada
            if mat=='al_cab':
                if face=='cima': c=deg(H('#4df3f8','#64fbff','#9cfcff'),by*.6+(1-abs(bx-.5)*2)*.35)
                elif face=='baixo': c=cor('#1ea7db') if .2<bx<.8 and .2<by<.8 else cor('#28b3e8')
                elif face=='tras': c=deg(H('#3ee5ea','#64fbff','#80fcff'),1-abs(bx-.5)*2)*(1-.12*by)
                elif lado:
                    c=deg(H('#4ce9ff','#4ce9ff','#3de0f7','#36d7ee'),by)
                    if by>.45 and abs(bx-.5)<(by-.3)*.75: c=deg(H('#28b3e8','#22cfff'),(by-.45)*2)
                else: c=deg(H('#9cfcff','#64fbff','#3de0f7','#4ce9ff','#2cd5ec'),by+(abs(bx-.5)<.3)*.12)
            elif mat=='al_corpo': c=deg(H('#1ea7db','#28b3e8','#3487c0','#4dabec'),by+j*4)
            elif mat=='al_membro': c=deg(H('#22cfff','#10c1ff','#28b3e8') if (x//2)%2 else H('#50d9ff','#46d0ff','#28c7ff'),by)
            elif mat=='al_saia':
                c=deg(H('#2983d1','#2e87d6','#4b9be6'),by); al=165
                if face in('cima','baixo'): al=0
                elif y>=h-[5,1,3,0,4,2,5,1][(x//2+(3 if lado else 0))%8]: al=0
            else: c=cor('#22cfff'); al=0
            a[y,x,:3]=np.clip(c*(1+j)*(.9 if face=='baixo' else 1),0,255); a[y,x,3]=al
    if mat.startswith('al_asa') and face in('frente','tras'):
        # raminho: nervura principal que sobe e galhos que pendem
        def tr(x0,y0,x1,y1,g,c0,c1):
            n=60
            for k in range(n+1):
                t=k/n; X=x0+(x1-x0)*t; Y=y0+(y1-y0)*t; c=cor(c0)*(1-t)+cor(c1)*t
                for dy in range(g):
                    for dx in range(g):
                        xx,yy=int(X*(w-g)+dx),int(Y*(h-g)+dy)
                        if 0<=xx<w and 0<=yy<h: a[yy,xx,:3]=c; a[yy,xx,3]=245
        g=2 if w<22 else 3
        tr(.12,.42,.32,.95,g,'#28b3e8','#429bda'); tr(.38,.33,.55,.8,g,'#28b3e8','#429bda'); tr(.66,.2,.82,.58,g,'#22cfff','#429bda')
        tr(0,.45,.7,.2,g,'#4ce9ff','#22cfff'); tr(.7,.2,1,0,g,'#22cfff','#9cfcff'); tr(.7,.2,1,.3,g,'#22cfff','#28b3e8')
        if (face=='frente')==mat.endswith('_d'): a=a[:,::-1]
    return a
def pinta(mat,face,w,h,rng):
    if mat.startswith('al_'): return pinta_allay(mat,face,w,h)
    base,var,tipo,sec=MAT[mat]; b=cor(base); s=cor(sec) if sec else b*.8
    a=np.zeros((h,w,4)); mist=np.zeros((h,w))
    yy,xx=np.mgrid[0:h,0:w]
    if tipo=='manchas':
        for _ in range(max(1,w*h//70)):
            cx,cy,r=rng.uniform(0,w),rng.uniform(0,h),rng.uniform(1.6,4.2); mist=np.maximum(mist,((xx-cx)**2+((yy-cy)*1.2)**2<r*r)*1.)
    elif tipo=='manchinhas':
        for _ in range(w*h//22):
            cx,cy,r=rng.uniform(0,w),rng.uniform(0,h),rng.uniform(.6,1.5); mist=np.maximum(mist,((xx-cx)**2+(yy-cy)**2<r*r)*.65)
    elif tipo in('pelo','fogo'):
        for x in range(w):
            y=rng.randrange(0,4)
            while y<h: l=rng.randrange(1,4); mist[y:y+l,x]=rng.uniform(.35,.9); y+=l+rng.randrange(2,5)
        if tipo=='fogo': mist=np.clip(mist*.5+(1-yy/max(1,h-1))*.5,0,1)
    elif tipo=='penas': mist=(((xx+(yy//3)*2)%4==0)|(yy%3==2))*.42
    elif tipo=='la':
        for _ in range(w*h//7):
            x,y=rng.randrange(w),rng.randrange(h); mist[y,x]=.7
            if x+1<w: mist[y,x+1]=.45
            if y+1<h: mist[y+1,x]=.35
    elif tipo=='veios': mist=((xx+yy//4)%3==0)*.45
    elif tipo=='aneis': mist=(yy%3==0)*.75
    elif tipo=='dobras': mist=((xx+yy//7)%5==0)*.6
    elif tipo=='listras': mist=((((xx if face in('dir','esq') else yy)//3)%2)==0)*1. if face in('dir','esq','cima','baixo') else np.zeros((h,w))
    elif tipo=='escamas': mist=((((xx+(yy//2)*2)%4)==0)|(yy%4==3))*.55
    elif tipo=='placas': mist=((xx%7==0)|((yy+(xx//7%2)*3)%7==0))*.85
    elif tipo=='musculo':
        cx=w/2; mist=np.where((np.abs(xx+.5-cx)<.6)&(h>6)&(face in('frente','tras')),.35,0); mist=np.maximum(mist,((yy+(np.abs(xx-cx)//3).astype(int))%6==5)*.45)
    elif tipo=='asa': mist=(((xx+yy*2)%7==0)|(yy==0)|(yy==h-1)|(xx==w-1))*.8
    r=np.array([[rng.uniform(-var,var) for _ in range(w)] for _ in range(h)])
    c=(b*(1-mist[...,None])+s*mist[...,None])*(1+r[...,None])*LUZ[face]
    if face not in('cima','baixo') and h>5: c*=(1.05-.20*yy/(h-1))[...,None]          # mais escuro embaixo
    if tipo not in('asa','fogo') and w>3 and h>3:
        borda=((xx==0)|(xx==w-1)|(yy==h-1)); c*=np.where(borda,.88,1)[...,None]
    a[...,:3]=np.clip(c,0,255); a[...,3]=255
    if mat in TRANSP: a[...,3]=np.where(mist>.5,235,150)
    return a
def ret(face,u,v,w,h,d):
    return {'dir':(u,v+d,d,h),'frente':(u+d,v+d,w,h),'esq':(u+d+w,v+d,d,h),'tras':(u+2*d+w,v+d,w,h),'cima':(u+d,v,w,d),'baixo':(u+d+w,v,w,d)}[face]
def caixas(ps):
    for p in ps:
        for c in p['c']: yield c
        yield from caixas(p['f'])
def monta(nome,m):
    W,H=m['tam']; rng=random.Random(nome); cs=list(caixas(m['p']))
    iguais={}; unicas=[]                                     # peças repetidas dividem o mesmo pedaço da textura
    for c in cs:
        k=(c['t'],c['m'],tuple(map(str,c['e'])))
        if k in iguais: iguais[k].append(c)
        else: iguais[k]=[c]; unicas.append(k)
    ordem=sorted(unicas,key=lambda k:-(k[0][1]+k[0][2]))
    while True:
        livre=np.ones((H,W),bool); ok=True
        for k in ordem:
            w,h,d=k[0]; bw,bh=2*(w+d),h+d; pos=None
            I=np.zeros((H+1,W+1),int); I[1:,1:]=np.cumsum(np.cumsum(~livre,0),1)
            if bw<=W and bh<=H:
                s=I[bh:,bw:]-I[:-bh,bw:]-I[bh:,:-bw]+I[:-bh,:-bw]; z=np.argwhere(s==0)
                if len(z): pos=z[0]
            if pos is None: ok=False; break
            v,u=int(pos[0]),int(pos[1]); livre[v:v+bh,u:u+bw]=False
            for c in iguais[k]: c['uv']=(u,v)
        if ok: break
        if W<=H: W*=2
        else: H*=2
    m['tam']=(W,H); T=np.zeros((H,W,4)); B=np.zeros((H,W,4))
    for k in ordem:
        c=iguais[k][0]; u,v=c['uv']; w,h,d=c['t']
        for f in FACES:
            x,y,l,a=ret(f,u,v,w,h,d); T[y:y+a,x:x+l]=pinta(c['m'],f,l,a,rng)
            if c['m']=='crina_fogo': B[y:y+a,x:x+l]=T[y:y+a,x:x+l]*[.6,.6,.6,1]
        for e in c['e']:
            x,y,l,a=ret(e[0],u,v,w,h,d); ex,ey,ew,eh=e[1:5]
            x0,y0,x1,y1=max(0,ex),max(0,ey),min(l,ex+ew),min(a,ey+eh)
            if x1<=x0 or y1<=y0: raise SystemExit(f'{nome}: enfeite fora da face {e} em {c["t"]}')
            T[y+y0:y+y1,x+x0:x+x1,:3]=cor(e[5]); T[y+y0:y+y1,x+x0:x+x1,3]=255
            if len(e)>6: B[y+y0:y+y1,x+x0:x+x1,:3]=cor(e[5]); B[y+y0:y+y1,x+x0:x+x1,3]=255
            elif B[y+y0:y+y1,x+x0:x+x1].any(): B[y+y0:y+y1,x+x0:x+x1]=0
    def js(p): return dict(n=p['n'],p=p['p'],r=p['r'],c=[[*c['uv'],*c['p'],*c['t']] for c in p['c']],f=[js(x) for x in p['f']])
    nomes=[]
    def ver(ps):
        for p in ps: nomes.append(p['n']); ver(p['f'])
    ver(m['p']); assert len(nomes)==len(set(nomes)),(nome,'nome repetido',[n for n in nomes if nomes.count(n)>1])
    os.makedirs(RES+'/modelos',exist_ok=True)
    json.dump(dict(largura=W,altura=H,pecas=[js(p) for p in m['p']]),open(f'{RES}/modelos/{nome}.json','w'),separators=(',',':'))
    png(f'{RES}/textures/entity/{nome}.png',T); png(f'{RES}/textures/entity/{nome}_brilho.png',B)
    return T,B
def rot(r):
    x,y,z=[math.radians(a) for a in r]; cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def quads(ps,Rm=np.eye(3),t=np.zeros(3)):
    for p in ps:
        t2=t+Rm@np.array(p['p'],float); R2=Rm@rot(p['r'])
        for c in p['c']:
            (x,y,z),(w,h,d)=c['p'],c['t']; X,Y,Z=x+w,y+h,z+d; u,v=c['uv']
            # canto em (u menor, v menor), direção de u, direção de v — a mesma ordem do Minecraft
            for f,o,a,b in[('frente',(x,y,z),(w,0,0),(0,h,0)),('tras',(X,y,Z),(-w,0,0),(0,h,0)),('dir',(x,y,Z),(0,0,-d),(0,h,0)),('esq',(X,y,z),(0,0,d),(0,h,0)),('cima',(x,y,Z),(w,0,0),(0,0,-d)),('baixo',(x,Y,Z),(w,0,0),(0,0,-d))]:
                yield t2+R2@np.array(o,float),R2@np.array(a,float),R2@np.array(b,float),ret(f,u,v,w,h,d)
        yield from quads(p['f'],R2,t2)
def foto(m,T,B,yaw,S=300,esc=4.6,pitch=14):
    img=np.zeros((S,S,3))+[96,120,140]; zb=np.full((S,S),1e9)
    V=rot((pitch,0,0))@rot((0,yaw,0))
    minx=1e9;transl=[]
    for q in quads(m['p']):
        (transl if (T[q[3][1]:q[3][1]+q[3][3],q[3][0]:q[3][0]+q[3][2],3]<255).any() else [None]).append(q)
    def des(q,mist):
        o,a,b,(tu,tv,tw,th)=q; o=V@(o-np.array([0,2.,0])); a=V@a; b=V@b; n=np.cross(a,b); n=n/(np.linalg.norm(n)+1e-9)
        P=np.array([o,o+a,o+a+b,o+b])*esc+S/2; x0,y0=np.floor(P[:,:2].min(0)).astype(int); x1,y1=np.ceil(P[:,:2].max(0)).astype(int)
        x0,y0,x1,y1=max(0,x0),max(0,y0),min(S,x1),min(S,y1)
        if x1<=x0 or y1<=y0: return
        yy,xx=np.mgrid[y0:y1,x0:x1]; px=(xx+.5-S/2)/esc-o[0]; py=(yy+.5-S/2)/esc-o[1]; det=a[0]*b[1]-a[1]*b[0]
        if abs(det)<1e-6: return
        s=(px*b[1]-py*b[0])/det; t=(a[0]*py-a[1]*px)/det; z=o[2]+s*a[2]+t*b[2]; ok=(s>=0)&(s<1)&(t>=0)&(t<1)
        sub=zb[y0:y1,x0:x1]; ok&=z<sub-1e-6
        tx=T[tv+np.clip((t*th).astype(int),0,th-1),tu+np.clip((s*tw).astype(int),0,tw-1)]; bx=B[tv+np.clip((t*th).astype(int),0,th-1),tu+np.clip((s*tw).astype(int),0,tw-1)]
        al=tx[...,3:]/255*ok[...,None]; luz=.72+.28*abs(n@np.array([.35,-.75,-.55])); c=np.where(bx[...,3:]>0,np.maximum(tx[...,:3],bx[...,:3]),tx[...,:3]*luz)
        i=img[y0:y1,x0:x1]; i[:]=i*(1-al)+c*al
        if not mist: sub[ok]=z[ok]
    solidos=[q for q in quads(m['p']) if not any(q[3]==t[3] for t in transl)]
    for q in solidos: des(q,False)
    for q in transl: des(q,True)
    return img
if __name__=='__main__':
    sai=sys.argv[1]; os.makedirs(sai,exist_ok=True); fileiras=[]
    for nome,m in M.items():
        T,B=monta(nome,m); f=[foto(m,T,B,y) for y in(35,90,205)]
        ys=[];[ys.extend([q[0][1],(q[0]+q[1]+q[2])[1]]) for q in quads(m['p'])]; xs=[abs((q[0]+q[1])[0]) for q in quads(m['p'])]
        print(nome,m['tam'],'topo',round((24-min(ys))/16,2),'fundo',round((24-max(ys))/16,2),'meia largura',round(max(xs)/16,2))
        fileiras.append(np.concatenate(f,1))
    for i in range(0,len(fileiras),4):
        a=np.concatenate(fileiras[i:i+4],0); png(f'{sai}/folha{i//4}.png',np.concatenate([a,np.full(a.shape[:2]+(1,),255)],2))
