"""Pranchas de 27/12/2026: barbaro-3-versoes, blaze-roda e ghast-gigante. Uso: nice -n 15 python pranchas27.py barbaro|blaze|ghast"""
import sys; QUAL=sys.argv[1:]; sys.argv=sys.argv[:1]
from base27 import *
import gerar27 as G, nether5
from gerar27 import texto,cola,casa,ESC
AM=(255,210,90); VD=(120,230,140); m=14
def tela(w,h): im=Image.new('RGB',(w,h),ESC); return im,ImageDraw.Draw(im)
def junta(bl,nome):
    im,_=tela(max(b.width for b in bl),sum(b.height for b in bl)); y=0
    for b in bl: im.paste(b,(0,y)); y+=b.height
    im.save(f'{AQUI}/{nome}.png')
def faixa(L,itens,titulo=None,letra=None,e=None):
    """uma linha de painéis: (legenda, peças, giro, inclinação da câmera)"""
    im,d=tela(len(itens)*(L[0]+m)+m,L[1]+(90 if titulo else 44)); y=8
    if titulo: x=m+(texto(d,(m,y),letra,30,VD)+14 if letra else 0); texto(d,(x,y+4),titulo,24); y+=44
    e=e or min(cabe(p,L,(a,),i) for _,p,a,i in itens)
    for j,(t,p,a,i) in enumerate(itens): texto(d,(m+j*(L[0]+m),y),t,18,AM); cola(im,p,m+j*(L[0]+m),y+28,L,a,e,pitch=i)
    return im
def gif(nome,ms,yaw,L=(520,560),pitch=10,dur=60):
    b=[limites(q,yaw,pitch) for q in ms]; mn=np.min([x[0] for x in b],0); mx=np.max([x[1] for x in b],0); e=min((L[0]-20)/(mx[0]-mn[0]),(L[1]-20)/(mx[1]-mn[1])); fs=[foto(q,yaw,e,L,pitch=pitch,centro=((mn[0]+mx[0])/2,(mn[1]+mx[1])/2)) for q in ms]
    pal=fs[0].quantize(255,dither=0); fs=[f.quantize(palette=pal,dither=0) for f in fs]; fs[0].save(f'{AQUI}/{nome}.gif',save_all=True,append_images=fs[1:],duration=dur,loop=0,disposal=1)
def barbaro():
    import modelos27 as M, machadoes27 as H, martelao27 as T
    va,vb,vc=M.barbaro(par=H.PARES['a'],pun=G.PUN['a']),T.barbaro_b(**T.REP),M.barbaro(par=H.PARES['c'],pun=G.PUN['c']); im,d=tela(5*374+m,56); texto(d,(m,12),'Piglin Bárbaro Mutante: as 3 versões (33% cada)',32); bl=[im]
    bl.append(faixa((614,430),[('A. Meia-lua: par igual',va,20,10),('B. Martelão de duas mãos',vb,20,10),('C. Par diferente: Duplo e Gancho',vc,20,10)],'Lado a lado, na mesma escala'))
    bl.append(faixa((360,340),[(t,vb,a,10) for t,a in(('Frente',0),('Três quartos',35),('Três quartos, outro lado',-35),('De lado',90),('Costas',205))],'Martelão: uma arma só, segurada pelas duas mãos','B'))
    im,d=tela(5*374+m,420); L=(360,370); solo=G.V3(T.peca(T.LONGO,20)); j=T.jogador_b(); cx=lambda i:m+i*374
    for i,t in enumerate(('Em 3D','Em 3D, a face que bate','Nas duas mãos do jogador','','Ícone no inventário')): texto(d,(cx(i),8),t,18,AM)
    e=cabe(solo,L,(62,-30)); cola(im,solo,cx(0),36,L,62,e); cola(im,solo,cx(1),36,L,-30,e); e=cabe(j,L,(-50,25)); cola(im,j,cx(2),36,L,25,e); cola(im,j,cx(3),36,L,-50,e)
    d.rectangle((cx(4),36,cx(4)+359,405),fill=(198,198,198)); texto(d,(cx(4)+12,42),'normal: netherita, Meia-lua, Martelão, Duplo, Gancho',12,(50,50,50),False); fila=(TX['netherite_axe'],H.PARES['a'][0][0],T.ICONE[0],H.PARES['c'][0][0],H.PARES['c'][1][0])
    for i,a in enumerate(fila): casa(im,cx(4)+20+i*42,66,a,32)
    texto(d,(cx(4)+12,112),'ampliado',14,(50,50,50),False); casa(im,cx(4)+68,140,T.ICONE[0],224); bl.append(im)
    bl.append(G.anima('barbaro-ataque-martelao',T.GOLPE_B,30,'Golpe da B: pancada de cima para baixo',T.barbaro_b))
    pc=[(44,34),(36,-16),(36,-16),(48,6),(52,24)]; bl.append(G.anima('barbaro-ataque-par-diferente',[(t,n,{**k,'pun':p,'braco':(k['braco'][0],k['braco'][1]+a),'par':H.PARES['c']}) for (t,n,k),p,a in zip(G.GOLPE,pc,(0,22,22,14,0))],20,'Golpe da C: Duplo e Gancho',M.barbaro))
    junta(bl,'barbaro-3-versoes')
def blaze():
    import blaze27 as Z
    ant=nether5.N['blaze']; jogo=O['blaze']; L=(420,440); im,d=tela(4*434+m,56); texto(d,(m,12),'Blaze Mutante: a roda de varas, sem punhos e sem magma',32); bl=[im]
    es=[cabe(x,L,(0,35,90,205)) for x in(ant,*[Z.blaze(q,.1) for q in 'abc'])]; e=min(es)
    bl.append(faixa(L,[('Blaze do jogo, mesma escala',jogo,35,10),('Desenho anterior',ant,0,10),('Desenho anterior',ant,35,10),('Teste: a A com a faixa na testa',Z.blaze('a',.1,True),0,10)],e=e))
    for q in 'abc': b=Z.blaze(q,.1); bl.append(faixa(L,[('Frente',b,0,10),('Três quartos',b,35,10),('De lado',b,90,10),('Costas',b,205,10)],Z.ID[q].split(': ')[0]+': '+Z.ID[q].split(': ')[1],q.upper(),e=e))
    junta(bl,'blaze-roda'); gif('blaze-roda-girando',[Z.blaze('b',i/48) for i in range(48)],25,dur=60)
def ghast():
    import ghast27 as Z
    im,d=tela(6*334+m,56); texto(d,(m,12),'Ghast Mutante gigante: 3 opções',32); bl=[im]; s='steve'; import machadoes27
    k=.9375/4.5; st=P('s',(0,0,0),(0,0,0),[B(s,(0,0),-4,-8,-4,8,8,8),B(s,(16,16),-4,0,-2,8,12,4),B(s,(40,16),-8,0,-2,4,12,4),B(s,(32,48),4,0,-2,4,12,4),B(s,(0,16),-4,12,-2,4,12,4),B(s,(16,48),0,12,-2,4,12,4)]); st['s']=k
    ls=[('Jogador',[st]),('Ghast do jogo',O['ghast'])]+[('%s. %s'%(q.upper(),Z.ID[q].split(':')[0]),Z.ghast(q,.1)) for q in 'abc']; W=6*334+m; H=560; b=[limites(p,25) for _,p in ls]; vao=9; tot=sum(x[1][0]-x[0][0] for x in b)+vao*4; alt=max(x[1][1]-x[0][1] for x in b); e=min((W-3*m)/tot,(H-90)/alt)
    im,d=tela(W,H+60); texto(d,(m,8),'Tamanho de verdade: todos na mesma escala',24); d.rectangle((m,46,W-m-1,H+45),fill=FUNDO); x=m*1.5; vao=(W-3*m-60-sum(q[1][0]-q[0][0] for q in b)*e)/4/e
    for (t,p),q in zip(ls,b):
        w=int((q[1][0]-q[0][0])*e)+6; h=int((q[1][1]-q[0][1])*e)+6; im.paste(foto(p,25,e,(w,h)),(int(x),H+36-h)); d=ImageDraw.Draw(im); texto(d,(int(x) if t!='Ghast do jogo' else int(x),52),'%s: uns %.0f blocos'%(t,(q[1][1]-q[0][1])*4.5/16) if t[0]!='J' else t,17); x+=w+vao*e
    bl.append(im); L=(320,400)
    for q in 'abc':
        c,n=Z.ghast(q,.1),Z.ghast(q,.1,True); bl.append(faixa(L,[('Calmo, de frente',c,0,10),('Três quartos',c,35,10),('De lado',c,90,10),('Costas',c,205,10),('Por baixo',c,20,-40),('Atacando',n,15,10)],Z.ID[q],q.upper()))
    junta(bl,'ghast-gigante'); gif('ghast-gigante-tentaculos',[Z.ghast('a',i/40) for i in range(40)],25,dur=80)
def quadrada():
    import ghast27 as Z, machadoes27
    L=(340,440); W=6*354+m; im,d=tela(W,56); texto(d,(m,12),'Ghast Mutante D: cabeça quadrada, degrau em cima e os tentáculos da A',32); bl=[im]
    a,aa,c,n=Z.ghast('a',.1),Z.ghast('a',.1,True),Z.ghast('d',.1),Z.ghast('d',.1,True); vs=((0,10),(35,10),(90,10),(205,10),(20,-40)); e=min(cabe(p,L,(y,),i) for p in(a,c) for y,i in vs); e=min(e,cabe(n,L,(15,)),cabe(aa,L,(15,)))
    for t,l,p,q in(('Cabeça em cubo (36 x 36 x 36 pixels)','D',c,n),('Anterior, para comparar (mesma escala)','A',a,aa)): bl.append(faixa(L,[(s,p,y,i) for s,(y,i) in zip(('Calmo, de frente','Três quartos','De lado','Costas','Por baixo'),vs)]+[('Atacando',q,15,10)],t,l,e=e))
    s='steve'; st=P('s',(0,0,0),(0,0,0),[B(s,(0,0),-4,-8,-4,8,8,8),B(s,(16,16),-4,0,-2,8,12,4),B(s,(40,16),-8,0,-2,4,12,4),B(s,(32,48),4,0,-2,4,12,4),B(s,(0,16),-4,12,-2,4,12,4),B(s,(16,48),0,12,-2,4,12,4)]); st['s']=.9375/4.5
    alt=lambda p:(lambda b:(b[1][1]-b[0][1])*4.5/16)(limites(p,0,0)); h=alt(c); print('altura natural da D em blocos',round(h,1),'jogador',round(alt([st]),2),'ghast',round(alt(O['ghast']),1)); H=600
    def tam(b): r=P('esc',(0,0,0),(0,0,0),[],Z.ghast('d',.1)); r['s']=b/h; return [r]
    ls=[('Jogador',[st]),('Ghast do jogo: uns %.0f blocos'%alt(O['ghast']),O['ghast']),('D com uns 17 blocos',tam(17)),('D com uns 27 blocos',tam(27)),('27 blocos, atacando',[dict(tam(27)[0],f=Z.ghast('d',.1,True))])]; b=[limites(p,25) for _,p in ls]; e=(H-60)/max(q[1][1]-q[0][1] for q in b)
    im,d=tela(W,H+60); texto(d,(m,8),'Tamanho: todos na mesma escala',24); d.rectangle((m,46,W-m-1,H+45),fill=FUNDO)
    for (t,p),q,cx in zip(ls,b,(110,400,800,1300,1830)):
        w=int((q[1][0]-q[0][0])*e)+6; k=int((q[1][1]-q[0][1])*e)+6; im.paste(foto(p,25,e,(w,k)),(cx-w//2,H+36-k)); d=ImageDraw.Draw(im); l=d.textlength(t,font=fonte(17)); texto(d,(cx-l/2,H+36-k-24),t,17)
    bl.append(im); junta(bl,'ghast-cabeca-quadrada'); gif('ghast-cabeca-quadrada-tentaculos',[Z.ghast('d',i/40) for i in range(40)],25,dur=80)
def mede(im,cx0,y0,L,w,dw,e):
    """mede a cabeça na imagem pronta: largura na linha dos olhos; altura da base do degrau até onde a parte branca de baixo acaba"""
    a=np.array(im)[y0:y0+L[1],cx0:cx0+L[0]].astype(int); br=(abs(a-np.array(FUNDO)).sum(2)>30); m_=L[0]//2
    y=int(np.where(br[:,m_])[0][0]+18*e); xs=np.where(br[y])[0]; larg=xs[-1]-xs[0]+1
    topo=int(np.median([np.where(br[:,x])[0][0] for x in(xs[0]+3,xs[-1]-3)])); fundo=min(topo+int(np.argmin(br[topo:,x])) for x in range(m_-int(13*e),m_+int(13*e)))
    return int(larg),int(fundo-topo)
def cubo(rec='2'):
    import ghast27 as Z, machadoes27
    T={'1':'1. Cubo exato','2':'2. Um pouco mais larga (40 x 36)','3':'3. Cubo exato, degrau bem fino'}; L=(500,560); W=4*(L[0]+m)+m; cx=lambda i:m+i*(L[0]+m); im,d=tela(W,56); texto(d,(m,12),'Ghast Mutante: a cabeça em cubo, sem peça embaixo',32); bl=[im]
    ps={v:Z.ghast_cubo(v,.1) for v in '123'}; todos=[(p,y,i) for p in ps.values() for y,i in((0,0),(90,0),(35,10))]; e=min(cabe(p,L,(y,),i) for p,y,i in todos); jogo=lambda:[dict(P('j',(0,0,0),(0,0,0),[],O['ghast']),s=36/16)]
    for t,y,i in(('De frente, câmera reta',0,0),('Três quartos',35,10),('De lado, câmera reta',90,0)):
        im,d=tela(W,L[1]+74); texto(d,(m,6),t,24)
        for j,(n,p) in enumerate((('Ghast do jogo, ampliado',jogo()),*[(T[v],ps[v]) for v in '123'])):
            texto(d,(cx(j),42),n,19,VD if j and '123'[j-1]==rec else AM)
            b=limites(p,y,i); yc=b[0][1]+(L[1]/2-14)/e; cola(im,p,cx(j),68,L,y,e,pitch=i,centro=(0,yc))     # todos alinhados pelo topo
            if i==0 and j:
                v='123'[j-1]; w,h=mede(im,cx(j),68,L,Z.CUBOS[v][0],0,e); print(t,T[v],'largura',w,'altura',h,'razão',round(w/h,3)); d=ImageDraw.Draw(im); texto(d,(cx(j)+10,68+L[1]-30),f'cabeça: {w} x {h}',18)
        bl.append(im)
    c,n=ps[rec],Z.ghast_cubo(rec,.1,True); bl.append(faixa(L,[('Costas',c,205,10),('Por baixo',c,20,-40),('Atacando, de frente',n,0,0),('Atacando, três quartos',n,30,10)],T[rec],None))
    s='steve'; st=P('s',(0,0,0),(0,0,0),[B(s,(0,0),-4,-8,-4,8,8,8),B(s,(16,16),-4,0,-2,8,12,4),B(s,(40,16),-8,0,-2,4,12,4),B(s,(32,48),4,0,-2,4,12,4),B(s,(0,16),-4,12,-2,4,12,4),B(s,(16,48),0,12,-2,4,12,4)]); st['s']=.9375/4.5
    alt=lambda p:(lambda b:(b[1][1]-b[0][1])*4.5/16)(limites(p,0,0)); esc=17/alt(c); print('escala para 17 blocos',round(esc,3),'cabeça em blocos',[round(q*4.5/16*esc,1) for q in Z.CUBOS[rec][:2]]); r=lambda p:[dict(P('esc',(0,0,0),(0,0,0),[],p),s=esc)]
    ls=[('Jogador',[st]),('Ghast do jogo: uns 8 blocos',O['ghast']),('Mutante: 17 blocos',r(c)),('Atacando',r(n))]; b=[limites(p,25,0) for _,p in ls]; H=600; e=(H-60)/max(q[1][1]-q[0][1] for q in b); im,d=tela(W,H+60); texto(d,(m,8),'Tamanho no jogo: 17 blocos de altura total, todos na mesma escala',24); d.rectangle((m,46,W-m-1,H+45),fill=FUNDO)
    for (t,p),q,x in zip(ls,b,(150,560,1130,1700)):
        w=int((q[1][0]-q[0][0])*e)+6; k=int((q[1][1]-q[0][1])*e)+6; im.paste(foto(p,25,e,(w,k),pitch=0),(x-w//2,H+36-k)); d=ImageDraw.Draw(im); l=d.textlength(t,font=fonte(17)); texto(d,(x-l/2,H+36-k-24),t,17)
    bl.append(im); junta(bl,'ghast-cubo'); gif('ghast-cubo-tentaculos',[Z.ghast_cubo(rec,i/40) for i in range(40)],25,pitch=0,dur=80)
if __name__=='__main__':
    for q in QUAL: globals()[q](); print(q,'ok')
