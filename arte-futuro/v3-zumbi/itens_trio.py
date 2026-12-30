#!/usr/bin/env python3
"""Ícones de 16x16 da Gosma de Zumbi, do Bucho de Afogado e da Faixa da Múmia (3 versões de cada) e a poça em que o jogador vira.
Traços e contorno de arte/itens.py, só importado. Uso: source ambiente.sh; $PY itens_trio.py. Refaz itens-trio.png."""
from golpes_comum import *
from itens import novo,traco,elipse,pts,fim
import golpes_zumbi as GZ
I={}
VE,VC,VS,AZ,RX='#6f9152','#a9cc86','#456033','#12a3a3','#4a3aa0'
# ---- Gosma de Zumbi
a=novo(); traco(a,[(3.4,5.6),(8,4.4),(12.4,3.2)],VE,(2.5,2.1)); traco(a,[(3.2,7),(3.4,10.6)],VE,(1.5,1.0)); traco(a,[(7.4,6),(7.6,11),(7.6,13)],VE,(2.2,1.0)); elipse(a,7.6,12.9,1.7,1.6,VE); traco(a,[(11.8,5),(12,8.6)],VE,(1.4,.9)); pts(a,VC,(3,4),(4,4),(2,5),(3,5),(8,3),(9,3),(7,12),(3,10)); pts(a,AZ,(11,3),(12,3),(12,4)); pts(a,RX,(7,7),(8,7),(8,8)); pts(a,VS,(5,7),(10,5),(9,6),(9,7)); I['gosma_a']=('Gosma A, Escorrendo',a)
a=novo(); traco(a,[(2.6,12),(12.4,12)],VE,(1.9,1.9)); elipse(a,7,10.4,4.4,2.6,VE); elipse(a,9.3,6.6,2.7,2.7,'#8fb56d'); traco(a,[(3.8,6.4),(3.8,6.4)],'#8fb56d',(1.2,1.2)); traco(a,[(5.4,2.6),(5.4,2.6)],'#8fb56d',(.7,.7)); pts(a,'#dcefc2',(8,5),(9,5),(8,6),(3,6)); pts(a,VC,(4,10),(5,9),(2,11)); pts(a,AZ,(11,11),(12,11),(12,12)); pts(a,RX,(5,12),(6,12),(6,13)); pts(a,VS,(8,10),(9,10),(10,10)); I['gosma_b']=('Gosma B, Poça com bolhas',a)
a=novo(); elipse(a,4.6,3.8,3.6,2.8,VE); traco(a,[(5.4,6),(7.6,9)],VE,(1.5,.9)); traco(a,[(7.6,9),(10,11)],VE,(.9,1.6)); elipse(a,10.6,11.6,3.5,2.7,VE); traco(a,[(2.8,5.6),(2.8,8)],VE,(1.0,.8)); pts(a,VC,(3,2),(4,2),(3,3),(9,10),(10,10),(9,11)); pts(a,AZ,(12,12),(13,12),(12,13)); pts(a,RX,(6,4),(6,5)); pts(a,VS,(7,8),(8,10)); I['gosma_c']=('Gosma C, Esticada',a)
# ---- Bucho de Afogado
BU,BC,BS,AG,AL='#4f9c8a','#9fe6d2','#2f6358','#8ff1d7','#5a8f1e'
a=novo(); traco(a,[(10.5,2),(10,5)],BU,(1.4,1.7)); elipse(a,7.5,9,5.4,4.6,BU); traco(a,[(3,11),(1.8,13)],BU,(1.4,.9)); pts(a,BC,(5,6),(4,7),(5,7),(4,8)); pts(a,BS,(8,12),(9,12),(10,11),(11,10),(8,9),(9,8)); pts(a,AL,(10,1),(11,1),(7,10),(7,11)); I['bucho_a']=('Bucho A, Estômago',a)
a=novo(); elipse(a,6.8,10,5.3,4.1,BU); elipse(a,9,8.6,4.2,3.6,BU); traco(a,[(10.4,5.6),(10.8,4.6)],BU,(1.3,1.2)); traco(a,[(8.4,2.4),(13.4,3.4)],BU,(1.4,1.4)); pts(a,AL,(9,5),(10,5),(11,5),(12,5),(12,6),(13,7),(13,8)); pts(a,BC,(4,8),(5,7),(3,9),(4,9),(8,1),(9,2)); pts(a,BS,(8,13),(9,12),(10,12),(11,11),(11,2),(11,3)); pts(a,AG,(7,10),(6,11)); I['bucho_b']=('Bucho B, Bolsa amarrada com alga',a)
a=novo(); elipse(a,9.3,6,4.8,4.2,BU); traco(a,[(6,8.5),(4.4,9.8)],BU,(2.2,1.9)); pts(a,'#12343a',(3,10),(4,10),(4,11),(5,11),(3,9)); traco(a,[(3,11.5),(2.6,13.8)],AG,(1.2,1.2)); pts(a,AG,(6,13),(5,12)); pts(a,AL,(3,13),(2,12)); pts(a,BC,(8,3),(7,4),(8,4),(7,5)); pts(a,BS,(11,9),(12,8),(13,7)); I['bucho_c']=('Bucho C, Entornando',a)
# ---- Faixa da Múmia
FA,FC,FS='#d9c290','#f3e4bb','#97804f'
a=novo(); traco(a,[(9,11),(11.6,12.6),(14,13.4)],FA,(1.7,1.2)); [elipse(a,x,6.6,3.6,4.7,FA) for x in(11,10,9,8,7,6)]; pts(a,FS,*[(x,y) for x,y in((9,3),(10,4),(10,5),(10,6),(10,7),(10,8),(10,9),(9,10),(13,5),(13,6),(13,7),(13,8))])
elipse(a,5.4,6.8,3.9,4.7,FC); pts(a,FS,(5,3),(6,3),(7,4),(8,5),(8,6),(8,7),(8,8),(7,9),(6,10),(5,10),(4,9),(3,8),(3,7),(3,6),(4,5),(5,5),(6,6),(6,7),(5,8)); pts(a,FS,(13,14),(11,13)); I['faixa_a']=('Faixa A, Rolo',a)
a=novo(); traco(a,[(9.6,9.4),(12,11.4),(13.4,13.6)],FA,(1.4,1.1)); traco(a,[(9.2,9.8),(5,8.8),(2.8,5.8),(4.4,3),(7.6,2.2),(10.8,3.6),(11.6,6.6),(9.2,9.8)],FA,(1.4,1.4)); traco(a,[(8.4,10.6),(5.4,13.2)],FA,(1.3,1.0)); elipse(a,9.2,9.6,2.0,1.9,FC); pts(a,FC,(6,1),(7,1),(8,1),(4,2),(2,5)); pts(a,FS,(4,8),(5,9),(11,4),(12,7),(8,9),(9,10),(10,11),(6,12),(12,13),(3,4)); I['faixa_b']=('Faixa B, Laço',a)
a=novo(); traco(a,[(10,11.6),(12.4,13),(14,12.4)],FA,(1.2,.9)); elipse(a,7,7.6,5.6,5.6,FA); [pts(a,FS,*p) for p in([(2,6),(3,6),(4,5),(5,5),(6,4),(7,4),(8,3),(9,3)],[(2,9),(3,9),(4,8),(5,8),(6,7),(7,7),(8,6),(9,6),(10,5),(11,5)],[(4,11),(5,11),(6,10),(7,10),(8,9),(9,9),(10,8),(11,8)],[(5,6),(6,8),(9,7),(8,11),(9,10)])]; pts(a,FC,(5,3),(6,3),(4,4),(5,4),(6,6),(7,6),(5,7)); I['faixa_c']=('Faixa C, Novelo',a)
RECOMENDA=('gosma_a','bucho_a','faixa_a')
ICONE={n:fim(a,n) for n,(_,a) in I.items()}
def sobre(b,f=(139,139,139)): return b[...,:3]*(b[...,3:]/255)+np.array(f)*(1-b[...,3:]/255)
def grande(b,k=9): x=np.kron(sobre(b),np.ones((k,k,1))); i=np.zeros((400,400,3))+FUNDO; i[100:100+16*k,100:100+16*k]=x; q=np.zeros((400,400),bool); q[100:100+16*k,100:100+16*k]=True; return i,q
def inventario(ls,k=3,cols=9):
    """vagas do inventário do jogo (18x18), k pixels de tela por pixel"""
    R=(len(ls)+cols-1)//cols; g=np.zeros((18*R+8,18*cols+8,3))+198; g[:2]=255; g[:,:2]=255; g[-2:]=85; g[:,-2:]=85
    for i in range(R*cols):
        y,x=4+18*(i//cols),4+18*(i%cols); g[y:y+18,x:x+18]=55; g[y+1:y+18,x+1:x+18]=255; g[y+1:y+17,x+1:x+17]=139
        if i<len(ls): g[y+1:y+17,x+1:x+17]=sobre(ls[i])
    g=np.kron(g,np.ones((k,k,1))); H,W=g.shape[:2]; S=max(H,W)+100; im=np.zeros((S,S,3))+FUNDO; q=np.zeros((S,S),bool); im[50:50+H,50:50+W]=g; q[50:50+H,50:50+W]=True; return im,q
# ---- a poça do jogador: 1,2 bloco, só gosma verde, igual para qualquer skin
def _verde(borda):
    def g(face,w,h,rng):
        cs=GZ.CORES['pele']; a=DESENHO['pele_esc0'](face,w,h,rng)
        if not borda: return a
        if face!='cima': a[...,3]=0; return a
        f=[rng.uniform(0,6.28) for _ in range(3)]
        for y in range(h):
            for x in range(w):
                u,v=(x+.5-w/2)/(w/2),(y+.5-h/2)/(h/2); t=math.atan2(v,u); r=math.hypot(u,v); b=.85+.08*math.sin(3*t+f[0])+.05*math.sin(5*t+f[1]); c=cs[rng.randrange(len(cs)//3,len(cs))]
                a[y,x]=(*np.minimum(255,c*(.75 if r>b-.12 else 1.05)),255 if r<b else 0)
        return a
    return g
DESENHO['verde_chao']=_verde(True); DESENHO['verde']=_verde(False)
def poca_jogador(mexe=0,k=1):
    """mexe=1: deslizando para -z, comprida, com o monte na frente e gotas atrás"""
    ps=[P('pj_chao',(0,23.4,3*mexe),(0,0,0),[C(-10,0,-10,20,1,20,'verde_chao')]),P('pj_monte',(0,24,-3*mexe),(0,12*(1-mexe),0),[C(-5.5,-2,-5,11,2,10,'verde'),C(-3.5,-3,-3,7,1,6,'verde')]),P('pj_bolha',(3,21.6,1+3*mexe),(0,30,0),[C(-1.5,-1.5,-1.5,3,3,3,'bolha_z')])]
    ps[0]['k']=(k*(1-.2*mexe),1,k*(1+.45*mexe)); ps[1]['k']=(k*(1-.1*mexe),1+.25*mexe,k)
    if mexe: ps+=[P(f'pj_gota{i}',(x,23.5,z),(0,i*40,0),[C(-s/2,-.5,-s/2,s,1,s,'verde')]) for i,(x,z,s) in enumerate(((-3,20,4),(3,24,3),(-1,29,2)))]
    return monta('poca_jogador',dict(tam=(128,64),p=ps))
if __name__=='__main__':
    assert len({c for b in ICONE.values() for c in [b.tobytes()]})==9
    mc=lambda n:desenho.tex('i:'+n)[:16]; L=[]; K=list(I)
    for i,t in enumerate(('GOSMA DE ZUMBI','BUCHO DE AFOGADO','FAIXA DA MÚMIA')):
        ns=K[i*3:i*3+3]; L+=[titulo(t),linha([grande(ICONE[n]) for n in ns],[I[n][0]+(' (recomendo)' if n in RECOMENDA else '') for n in ns])]
    linhas=[]
    for i,v in enumerate((('rotten_flesh','slime_ball','string'),('nautilus_shell','kelp','leather'),('paper','string','bone'))): linhas+=[ICONE[n] for n in K[i*3:i*3+3]]+[mc(n) for n in v]+[np.zeros((16,16,4))]*3
    L+=[titulo('NO INVENTÁRIO, AO LADO DE ITENS DO MINECRAFT'),linha([inventario(linhas,3),inventario([ICONE[n] for n in RECOMENDA],1,3)],['3 versões de cada','16x16 real'])]
    f=lambda c,y=35:foto_chao(c,y,8,1100,14); L+=[titulo('USANDO A GOSMA: O JOGADOR VIRA POÇA POR 3 SEGUNDOS'),
        linha([f(jogador(0)),f(junta(jogador(0,y=-13,k=(1.15,.8,1.15),bracos='junto'),poca_jogador(k=.8))),f(poca_jogador()),f(poca_jogador(1),70)],['1. Usa','2. Derrete','3. Poça','4. Desliza'])]
    print('peças da poça',conta(poca_jogador()[0])); salva(AQUI+'/itens-trio.png',L)
