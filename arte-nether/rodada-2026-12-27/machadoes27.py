"""Machadões do Piglin Bárbaro (27/12/2026). Cada um é uma figura 32x32 só: serve de ícone e, com grossura por material, de peça em 3D.
u = distância ao longo do cabo (do pé para a ponta); v = para o lado da lâmina."""
from base27 import *
from base27 import _z,_t
for _n,_c in(('netherite_axe','item/netherite_axe'),('steve','entity/player/wide/steve')): TX[_n]=np.array(Image.open(io.BytesIO(_z.read(_t+_c+'.png'))).convert('RGBA')).astype(float)
_y,_x=np.mgrid[0:32,0:32]; U=((_x+.5)+(31.5-_y))/2**.5; W=((31.5-_y)-(_x+.5))/2**.5
OURO=['#fffbd6','#fdf55f','#fad64a','#e9b115','#b26411','#75370f']; COURO=['#a3623c','#83492c','#6b3a22','#4a2616']; PRESA=['#fff6cf','#ffefae','#e6dc98','#b9b878']; CABO=['#896727','#684e1e','#493615','#281e0b']
def tom(p,k): return cor(p[int(np.clip(round(k),0,len(p)-1))])
def desenha(partes):
    """partes: (material, máscara, grossura, tom por pixel). A última por cima. Contorno escuro por dentro, como nos itens do jogo"""
    a=np.zeros((32,32,4)); g=np.zeros((32,32)); m=np.full((32,32),'',object); bs=TX['gilded_blackstone']
    for mat,mk,gr,tm in partes:
        for y,x in zip(*np.where(mk)):
            k=tm[y,x] if isinstance(tm,np.ndarray) else tm
            a[y,x]=bs[y%16,x%16]*[1.15,1.15,1.15,1] if mat=='pedra' else tom(dict(ouro=OURO,couro=COURO,presa=PRESA,cabo=CABO)[mat],k); g[y,x]=gr; m[y,x]=mat
    v=np.pad(a[...,3]>0,1); borda=(a[...,3]>0)&~(v[:-2,1:-1]&v[2:,1:-1]&v[1:-1,:-2]&v[1:-1,2:])
    esc=dict(ouro='#75370f',pedra='#15101a',couro='#38190d',presa='#8d8a55',cabo='#281e0b')
    for y,x in zip(*np.where(borda)): a[y,x]=cor(esc[m[y,x]])
    a[...,:3]=np.clip(a[...,:3],0,255); return a,g
def cabo(topo,pe=2.5,punho=(6,15)):
    r=[('cabo',(abs(W)<1.5)&(U>pe)&(U<topo),2,np.where(W>.3,0,np.where(W<-.6,2,1))),('couro',(abs(W)<2)&(U>punho[0])&(U<punho[1]),3,np.where((U*1.0).astype(int)%3==0,3,np.where(W>0,0,1)))]
    return r+[('ouro',(abs(W)<2.4)&(U>pe-.8)&(U<pe+2.4),4,np.where(W>0,1,3))]
def presa(base,comp,larg,curva,lado):   # presa curva saindo das costas do machado
    k=np.clip((lado*W-2)/comp,0,1); return ('presa',(lado*W>1.5)&(lado*W<2+comp)&(abs(U-(base-curva*k**2))<larg*(1-k)+.55),3,np.where(U>base-curva*k**2,0,2))
def fio(borda,h,passo=1.25): return np.clip((borda-h)/passo,0,3)
def meia_lua():
    b=13.6-(U-26)**2/21; mk=(W>1)&(W<b)&(abs(U-26)<3.2+np.clip(W/13,0,1)**1.7*7.5)
    return desenha(cabo(34.5)+[presa(27,8.5,2.5,5,-1),('pedra',mk,4,0),('ouro',mk&(W>b-4.6),3,fio(b,W)),('ouro',mk&(W>b-1.6),2,1),('pedra',(abs(U-26)<4)&(abs(W)<3),6,0),('ouro',(abs(U-26)<1.6)&(abs(W)<1.6),7,2)])
def cutelo():
    mk=(W>.8)&(W<12.2)&(U>16.5)&(U<31.5); den=mk&~((W>10.9)&(abs(U-21.5)<.9))
    return desenha(cabo(34)+[('ouro',(W<-1)&(W>-6)&(abs(U-24)<3.4),5,np.where(U>25,1,3)),('pedra',den,4,0),('ouro',den&(W>8.2),3,fio(12.2,W,1.1)),
        ('couro',(abs(W+.2)<3.2)&((abs(U-19.6)<1.5)|(abs(U-28.2)<1.5)),6,np.where(W>0,0,1)),('ouro',den&(abs(W-6)<.9)&(abs(U-24)<.9),5,1)])
def duplo():
    h=abs(W); b=11.2-(U-26)**2/15; mk=(h>.8)&(h<b)&(abs(U-26)<2.6+np.clip(h/11,0,1)**1.6*6)
    return desenha(cabo(35)+[('ouro',mk,3,np.clip((b-h)/1.4,0,3)+(W<0)*.6),('ouro',mk&(h>b-1.6),2,1),('pedra',(abs(U-26)+h<5.2),6,0),('presa',(abs(W)<1.7*(1-np.clip((U-32)/8,0,1))+.5)&(U>32)&(U<39.5),3,np.where(W>0,0,2))])
def gancho():
    b=11-(np.clip(U-24,-20,20))**2/40; mk=(W>.8)&(W<b)&(U<29.5+W*.12)&(U>np.where(W<4.8,22.5,15.5+(W<6.2)*1.2)); q=(abs(W-(np.clip(U-31,0,12)**2)*.05)<2*(1-np.clip((U-31)/10,0,1))+.6)&(U>30)&(U<40.5)
    return desenha(cabo(33)+[('presa',q,3,np.where(W>np.clip(U-31,0,12)**2*.05,0,2)),('pedra',mk,4,0),('ouro',mk&(W>b-3.4),3,fio(b,W,1.1)),('ouro',(W<-1)&(W>-4.6)&(abs(U-26)<2.6),5,np.where(U>26,1,3)),('couro',(abs(W+.2)<2.8)&((abs(U-23.6)<1.3)|(abs(U-28.6)<1.3)),6,np.where(W>0,0,1))])
def peca(ag,centro=(10,21),espelha=True):   # voxels: grossura por material; centro = pixel do cabo que fica na mão
    a,g=ag
    if espelha: a,g=a[::-1,::-1].transpose(1,0,2),g[::-1,::-1].T
    c=[]
    for y in range(32):
        for x in range(32):
            if a[y,x,3]>100: e=g[y,x]; c.append(dict(p=(-e/2,y-centro[1]-.5,-(x-centro[0]+.5)),t=(e,1,1),fs={f:a[y:y+1,x:x+1] for f in FC},luz=False))
    return c
PARES=dict(a=(meia_lua(),meia_lua()),b=(cutelo(),cutelo()),c=(duplo(),gancho()))
ID=dict(a='Meia-lua: lâmina em arco e uma presa nas costas do machado',b='Cutelo: placa de pedra negra com fio de ouro lascado',c='Par diferente: o Duplo na mão direita e o Gancho na esquerda')
