#!/usr/bin/env python3
"""Folha de conferência icones-arcos.png. Uso: MCJAR=<minecraft-1.20.1-client.jar> python folha.py (depois de icones_arcos.py).
Do jar só se leem, para comparar, o arco e a pele do Steve; nada disso vai para A/ nem B/.
A mão usa as mesmas contas de posição do jogo para o arco (item/bow.json), mas é uma simulação feita fora dele."""
import io,os,sys,zipfile
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from icones_arcos import AQUI,ARCOS,QUADROS
MOD=AQUI+'/../../..'; Z=zipfile.ZipFile(os.path.expanduser(os.environ['MCJAR'])); T='assets/minecraft/textures/'
mc=lambda p:Image.open(io.BytesIO(Z.read(T+p+'.png'))).convert('RGBA')
ic=lambda d,n,q='':Image.open(f'{AQUI}/{d}/arco_{n}{q}.png'); mod=lambda n:Image.open(f'{MOD}/src/main/resources/assets/maismutantes/textures/item/{n}.png').convert('RGBA')
BOW=[mc('item/bow'+q) for q in QUADROS]; STEVE=np.array(mc('entity/player/wide/steve'))
NOME=dict(zip(ARCOS,('Madeira-raiz','Cobre oxidado','Ardósia e redstone','Ametista','Sculk'))); CH=dict(zip(ARCOS,('40%, deixa lento','25%, choque que salta','18%, flecha que estoura','12%, estoura no 3º acerto','5%, tiro sônico'))); LET=dict(zip(ARCOS,'DFGEH'))
FN=lambda t,b=True:ImageFont.truetype('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf',t)
W=2360; im=Image.new('RGB',(W,4200),'#262b33'); dr=ImageDraw.Draw(im)
def tx(x,y,s,t=20,c='#ffffff',b=True): dr.text((x,y),s,font=FN(t,b),fill=c)
def cola(a,x,y,l): a=a.resize((l,l),Image.NEAREST); im.paste(a,(int(x),int(y)),a)
def casa(x,y,l,g=2): dr.rectangle((x-g,y-g,x+l+g-1,y+l+g-1),fill='#ffffff'); dr.rectangle((x-g,y-g,x+l-1,y+l-1),fill='#373737'); dr.rectangle((x,y,x+l-1,y+l-1),fill='#8b8b8b')
# ------------------------------------------------------------------ simulação 3D
def R(e,g):
    c,s=np.cos(np.radians(g)),np.sin(np.radians(g)); m=np.eye(4); i,j=dict(x=(1,2),y=(2,0),z=(0,1))[e]; m[i,i]=m[j,j]=c; m[i,j]=-s; m[j,i]=s; return m
def Tr(*v): m=np.eye(4); m[:3,3]=v; return m
def Es(*v): return np.diag([*v,1.])
def quad(o,a,b,n,cor,k):
    """pontos de um quadrado: o canto, a e b lados"""
    g=(np.arange(k)+.5)/k; u,v=np.meshgrid(g,g); p=np.array(o)+u.ravel()[:,None]*np.array(a)+v.ravel()[:,None]*np.array(b); return p,np.tile(n,(k*k,1)),np.tile(cor,(k*k,1))
def item3d(img,k=12):
    a=np.array(img); n=a.shape[0]; e=1/n; o=[]; z0,z1=7.5/16,8.5/16; A=a[...,3]>0; ch=lambda y,x:0<=y<n and 0<=x<n and A[y,x]
    for y,x in np.argwhere(A):
        c=a[y,x,:3].astype(float); X,Y=x*e,1-(y+1)*e
        o+=[quad((X,Y,z1),(e,0,0),(0,e,0),(0,0,1),c,k),quad((X,Y,z0),(e,0,0),(0,e,0),(0,0,-1),c,k)]
        for (dy,dx),q,l,m in(((0,-1),(X,Y,z0),(0,e,0),(-1,0,0)),((0,1),(X+e,Y,z0),(0,e,0),(1,0,0)),((-1,0),(X,Y+e,z0),(e,0,0),(0,1,0)),((1,0),(X,Y,z0),(e,0,0),(0,-1,0))):
            if not ch(y+dy,x+dx): o.append(quad(q,l,(0,0,z1-z0),m,c,k))
    return [np.concatenate(i) for i in zip(*o)]
def caixa(x,y,z,w,h,d,u,v,k=18):
    o=[]
    def f(uu,vv,lw,lh,o0,a,b,n):
        for j in range(lh):
            for i in range(lw):
                c=STEVE[vv+j,uu+i]; o.append(quad(np.array(o0)+np.array(a)*i+np.array(b)*j,a,b,n,c[:3].astype(float),k)) if c[3] else None
    f(u+d,v+d,w,h,(x,y,z),(1,0,0),(0,1,0),(0,0,-1)); f(u+2*d+w,v+d,w,h,(x+w,y,z+d),(-1,0,0),(0,1,0),(0,0,1)); f(u,v+d,d,h,(x,y,z+d),(0,0,-1),(0,1,0),(-1,0,0)); f(u+d+w,v+d,d,h,(x+w,y,z),(0,0,1),(0,1,0),(1,0,0)); f(u+d,v,w,d,(x,y,z+d),(1,0,0),(0,0,-1),(0,-1,0)); f(u+d+w,v,w,d,(x,y+h,z+d),(1,0,0),(0,0,-1),(0,1,0))
    return [np.concatenate(i) for i in zip(*o)]
def leva(o,M): p,n,c=o; L=M[:3,:3]; q=n@np.linalg.inv(L); return p@L.T+M[:3,3],q/np.linalg.norm(q,axis=1,keepdims=True),c
def pinta(ob,w,h,E=None,centro=(0,0),fundo='#5f7a8d',ss=2):
    """E: escala sem perspectiva; sem E, câmera na origem, 70 graus"""
    p,n,c=[np.concatenate(i) for i in zip(*ob)]; w,h=w*ss,h*ss
    if E: X,Y,z=(p[:,0]-centro[0])*E*ss+w/2,h/2-(p[:,1]-centro[1])*E*ss,p[:,2]
    else: ok=p[:,2]<-.05; p,n,c=p[ok],n[ok],c[ok]; f=h/2/np.tan(np.radians(35)); X,Y,z=w/2-p[:,0]/p[:,2]*f,h/2+p[:,1]/p[:,2]*f,p[:,2]
    c=np.clip(c*(.62+.38*np.clip(n@np.array([.25,.75,.6]),0,1))[:,None]*1.06,0,255); X,Y=X.astype(int),Y.astype(int); ok=(X>=0)&(X<w)&(Y>=0)&(Y<h); i=(Y*w+X)[ok]; z=z[ok]; c=c[ok]; s=np.argsort(z,kind='stable')
    q=np.array(Image.new('RGB',(w,h),fundo),float).reshape(-1,3); q[i[s]]=c[s]; return Image.fromarray(q.reshape(h,w,3).astype(np.uint8)).resize((w//ss,h//ss),Image.BOX)
meio=Tr(-.5,-.5,-.5); D3=Tr(-1/16,-2/16,2.5/16)@R('x',-80)@R('y',260)@R('z',-40)@Es(.9,.9,.9)@meio; D1=Tr(1.13/16,3.2/16,1.13/16)@R('y',-90)@R('z',25)@Es(.68,.68,.68)@meio
def primeira(img,puxando,w,h):
    M=Tr(.56,-.52,-.72)
    if puxando: M=M@Tr(-.2785682,.18344387,.15731531)@R('x',-13.935)@R('y',35.3)@R('z',-9.785)@Tr(0,0,.04)@Es(1,1,1.2)@R('y',-45)
    return pinta([leva(item3d(img,40),M@D1)],w,h)
def terceira(img,w,h,giro):
    V=R('x',10)@R('y',giro)@Tr(0,1.501,0)@Es(-1,-1,1); u=Es(1/16,1/16,1/16); ob=[]
    for (px,py,pz),r,cx in(((0,0,0),(0,0),(-4,-8,-4,8,8,8,0,0)),((0,0,0),(0,0),(-4,0,-2,8,12,4,16,16)),((-1.9,12,0),(0,0),(-2,0,-2,4,12,4,0,16)),((1.9,12,0),(0,0),(-2,0,-2,4,12,4,16,48)),((-5,2,0),(-90,-5.7),(-3,-2,-2,4,12,4,40,16)),((5,2,0),(-90,28.6),(-1,-2,-2,4,12,4,32,48))):
        J=Tr(px/16,py/16,pz/16)@R('y',r[1])@R('x',r[0]); ob.append(leva(caixa(*cx),V@J@u))
        if px==-5: ob.append(leva(item3d(img),V@J@R('x',-90)@R('y',180)@Tr(1/16,2/16,-10/16)@D3))
    return pinta(ob,w,h,E=118,centro=(.22 if giro<0 else -.2,1.0))
# ------------------------------------------------------------------ folha
tx(24,16,'Ícones dos 5 arcos do Esqueleto Mutante: A, clássica, e B, com empunhadura de osso',32); tx(24,60,'32x32, como as outras armas do mod. Do mais comum (em cima) ao mais raro (embaixo). À esquerda, o arco no braço do mutante.',19,'#c3cad4',False)
y=100; CA,CB=250,1310
tx(CA,y,'A, clássica',26,'#ffd95a'); tx(CB,y,'B, osso do mutante',26,'#7be08d')
for x in(CA,CB): tx(x+330,y+6,'puxando: 0, 1 e 2',18,'#c3cad4',False); tx(x+890,y+6,'interface 4, 3 e 2',16,'#c3cad4',False)
y+=44
for n in ARCOS:
    dr.rectangle((12,y,W-12,y+282),fill='#323842'); tx(24,y+8,NOME[n],19); tx(24,y+34,CH[n],15,'#c3cad4',False)
    m=Image.open(f'{AQUI}/../materiais/soltas/{LET[n]}-parado.png').convert('RGBA'); m=m.crop((int(m.width*.40),0,m.width,m.height)); m.thumbnail((190,215),Image.LANCZOS); dr.rectangle((24,y+58,214,y+274),fill='#aeb6bd'); im.paste(m,(24+(190-m.width)//2,y+59),m)
    for d,x in(('A',CA),('B',CB)):
        casa(x,y+13,256,4); cola(ic(d,n),x,y+13,256)
        for k in(1,2,3): X=x+276+(k-1)*204; casa(X,y+40,192,3); cola(ic(d,n,QUADROS[k]),X,y+40,192)
        for l,yy in((64,24),(48,110),(32,180)): casa(x+900,y+yy,l); cola(ic(d,n),x+900,y+yy,l)
    y+=292
# inventário
y+=8; tx(24,y,'No inventário, em tamanho real: arco do Minecraft, os cinco da A, os cinco da B e itens já aprovados do mod',24); y+=42
ITS=[BOW[0]]+[ic('A',n) for n in ARCOS]+[BOW[0]]+[ic('B',n) for n in ARCOS]+[mod(n) for n in('machadao_duplo','martelao','facao','tentaculo_de_ghast','manopla_podre','sonar','branquia','bucho_de_afogado')]
for e in(2,3,4):
    p=18*e; tx(24,y+p//2-10,f'interface {e}',17,'#c3cad4',False); dr.rectangle((150,y-4,150+p*len(ITS)+8,y+p+4),fill='#c6c6c6')
    for i,a in enumerate(ITS): casa(154+e+i*p,y+e,16*e,e); cola(a,154+e+i*p,y+e,16*e)
    y+=p+16
# sem cor
y+=8; tx(24,y,'Sem cor e só o contorno: dá para distinguir pela forma?',24); y+=42
for d,x in(('A',24),('B',1200)):
    tx(x,y+50,d,30,'#ffd95a' if d=='A' else '#7be08d')
    for j in(0,1):
        for i,a in enumerate([BOW[0]]+[ic(d,n) for n in ARCOS]):
            g=np.array(a); g[...,:3]=np.array(a.convert('L'))[...,None] if j==0 else 0; X=x+44+i*176; casa(X,y+j*176,160); cola(Image.fromarray(g),X,y+j*176,160)
y+=2*176+8
# na mão
tx(24,y,'Na mão (simulação feita fora do jogo, com a posição do arco do Minecraft, que aparece na primeira coluna)',24); y+=42
cw=380
for d in'AB':
    g=[('Minecraft',BOW)]+[(NOME[n],[ic(d,n,q) for q in QUADROS]) for n in ARCOS]
    for i,(n,q) in enumerate(g):
        X=60+i*cw; im.paste(terceira(q[3],186,250,125),(X,y)); im.paste(primeira(q[0],0,276,155).crop((92,32,276,155)),(X+188,y)); im.paste(primeira(q[3],1,276,155).crop((92,30,276,155)),(X+188,y+125)); tx(X+4,y+226,n,14)
    tx(20,y+100,d,30,'#ffd95a' if d=='A' else '#7be08d'); y+=258
im.crop((0,0,W,y+8)).save(AQUI+'/icones-arcos.png'); print(W,y+8)
