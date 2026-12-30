"""Cajado (só o ícone), Bração Podre e Tentáculo de Ghast: 3 opções de cada (27/12/2026). Nenhum pixel do Minecraft nos ícones."""
from cajado27 import *
import gerar27 as G
OSC=['#aaa6b0','#77727d','#4d4952','#322f37']; ROSA=['#ffa39c','#f08080','#d96666','#b34a50','#8f3840']; VERDE=['#8fae52','#6a8a3a','#476127']; CASCO=['#6a6461','#454040','#2f2b2a','#1f1c1b']; CARNE=['#9b3b42','#7a2a33','#5e2229']
YY,XX=np.mgrid[0:32,0:32]+.5
def mapa(f,t,x0,y0,pal,g,luz='We'):
    for y,l in enumerate(t.strip().split('\n')):
        for x,q in enumerate(l):
            if q!='.': f.px(pal[q],(x0+x,y0+y),g=g,esc='',luz=q in luz)
def haste(f,a,b,r=1.7,nos=3): mk,s,v,R=tubo(np.array(bez(a,b)),lambda s:r+.7*(np.cos(s*np.pi*2*nos)>.72)); f.poe(mk,OSC,1.2-v*1.5,red(R,v)+.6,'#0b0a0d',.15)
# ---------------------------------------------------------------- Cajado
def caj_a():     # cabeça de três quartos: rosto, topo e lado
    f=Fig(); haste(f,(2.6,29.4),(17,15)); W,H_,D=11,11,5; x0,y0=14,8
    for d in range(D,0,-1):
        for i in range(W): f.px('#0b0a0d' if d==D or (i==0) else OSC[0 if (i+d)%5 else 1],(x0+i+d,y0-d),g=8,esc='')
        for j in range(H_): f.px('#0b0a0d' if d==D or j==H_-1 else '#29262e' if (j*3+d)%4 else '#37333d',(x0+W-1+d,y0-d+j),g=8,esc='')
    mapa(f,"""
kLlllllllmk
kllmmlllmmk
klmmmmmmmdk
kkkmmmmkkkk
kWWkmmkWWWk
kmeWkkWWemk
kmmkkkkkmdk
kmkkkkkkkdk
kkWWkWkWWkk
kdkkkkkkkdk
kkkkkkkkkkk
""",x0,y0,CP,10); return f.fim()
def caj_b():     # cabeça de frente, menor, e cabo comprido
    f=Fig(); haste(f,(2.4,29.6),(21,11),1.75,4); mk,s,v,R=tubo(np.array(bez((14.6,12.4),(19.6,17.4))),lambda s:1.5+0*s); f.poe(mk,OSC,1-v,3.4,'#0b0a0d')
    mapa(f,"""
kkkkkkkkkkk
kLllllllmdk
klmmmmmmmdk
kkkkmmmkkkk
kWWWkkkWWWk
kmeWWkWWemk
kmmkkkkkmdk
kmkkkkkkkdk
kkWWkWkWWkk
kdkkkkkkkdk
kkkkkkkkkkk
""",20,1,CP,9); return f.fim()
def caj_3d(l,ss=4):   # o modelo 3D aprovado desenhado no lugar do ícone (como o escudo e o tridente fazem no jogo)
    q=P('i',(0,0,0),(18,-28,38),[P('m',(0,0,0),(0,0,0),cajado3d())]) if 0 else P('i',(0,0,0),(12,30,38),cajado3d())
    e=cabe([q],(l*ss,l*ss),(0,),m=3.2*ss); mn,mx=limites([q],0); c=((mn[0]+mx[0])/2,(mn[1]+mx[1])/2); return np.array(foto([q],0,e,(l*ss,l*ss),centro=c,ss=1).resize((l,l),Image.BOX))
# ---------------------------------------------------------------- Bração
def podre(f,mk,s,v,R,sem=11,lim=.76): n_=np.random.default_rng(sem).random((16,16)).repeat(2,0).repeat(2,1); f.poe(mk&(n_>lim),VERDE,1-v,red(R,v),'#2c3d17',.5)
def bra_a():     # manopla: veste a mão. Punho de carne com a borda de osso e o casco em dois dedos
    f=Fig(); m=(XX>8)&(XX<24)&(YY>15)&(YY<27)|(XX>7)&(XX<25)&(YY>12)&(YY<17); t=np.clip((XX-8)/5,0,3.6); f.poe(m,ROSA,t,7,'#5e2229',.6); podre(f,m,0,XX*0,XX*0+4,3,.72)
    f.poe((XX>6)&(XX<26)&(YY>25)&(YY<30),OSSOW,np.clip((XX-6)/6,0,3),9,'#4f4c40',.3); f.poe((XX>10)&(XX<22)&(YY>27)&(YY<29),CARNE,2,5,'')
    for x0,x1,y0 in((6,15,2),(17,26,2)):
        mk=(XX>x0)&(XX<x1)&(YY>y0)&(YY<13)&~((YY<4)&((XX<x0+2)|(XX>x1-2))); f.poe(mk,CASCO,np.clip((XX-x0)/3,0,3),9,'#0f0e0d',.3)
    f.poe((XX>8)&(XX<24)&(YY>11)&(YY<14),VERDE,np.clip((XX-8)/6,0,2),9,'#2c3d17',.6)
    f.poe((XX>3)&(XX<8)&(YY>9)&(YY<18),CASCO,1.4,6,'#0f0e0d',.4); return f.fim()     # polegar
def bra_a3():    # caixas presas à mão do boneco: cobre da metade do antebraço para baixo
    r=liso(*ROSA[1:4],ROSA[1],sem=2); g=liso(*VERDE,sem=3); o=liso(*OSSOW[:3],sem=4); k=liso(*CASCO,sem=5)
    return P('mao',(-1,0,0),(0,0,0),[K(o,5,2,5,0,2.6,0,inf=.75),K(r,5,5,5,0,4.6,0,inf=.45),K(g,5,1,5,0,8.6,0,inf=.7),K(k,5,5,2,0,9.6,-1.9,inf=.55),K(k,5,5,2,0,9.6,1.9,inf=.55),K(k,2,3,2,3.4,7.4,-1,inf=.3)])
def bra_b():     # o mesmo braço, fino e dobrado no cotovelo, segurado pelo osso
    f=Fig(); mk,s,v,R=tubo(np.array(bez((4,28),(12,20))),lambda s:1.6+0*s); f.poe(mk,OSSOW,1.2-v*1.3,red(R,v),'#5d5a4c',.3)
    for x,y in((2.9,26.6),(5.6,29.2)): f.poe(np.hypot(XX-x,YY-y)<1.9,OSSOW,.7,4,'#5d5a4c')
    c=np.concatenate([bez((10,22),(17,15.5)),bez((17,15.5),(18.5,11),(21,6.2))]); mk,s,v,R=tubo(c,lambda s:np.interp(s,[0,.4,.52,.75,1],[2.7,3.4,4,3.7,4.5])); fe=(s>.93)&(abs(v)<.24); mk&=~fe
    f.poe(mk,ROSA,1.6-v*1.6,red(R,v),'#5e2229',.6); podre(f,mk&(s<.7),s,v,R,8,.7); f.poe(mk&(s<.07),CARNE,1,red(R,v)+.5,'#3f141a',.5); f.poe(mk&(s>.7)&(s<.78),VERDE,1-v,red(R,v),'#2c3d17',.5); f.poe(mk&(s>=.78),CASCO,1.4-v*1.3,red(R,v)+1.2,'#0f0e0d',.3); return f.fim()
def bra_c():     # clava: só o punho com casco, enfiado num osso comprido, amarrado com couro
    f=Fig(); mk,s,v,R=tubo(np.array(bez((3.6,28.4),(20,12))),lambda s:1.6+0*s); f.poe(mk,OSSOW,1.2-v*1.4,red(R,v),'#5d5a4c',.3); f.poe(mk&(s>.12)&(s<.36),COURO,1.4-v+((s*50).astype(int)%2),red(R,v)+.8,'#38190d')
    for x,y in((2.6,27),(5.2,29.6)): f.poe(np.hypot(XX-x,YY-y)<1.9,OSSOW,.7,4,'#5d5a4c')
    c=np.array(bez((13.5,18.5),(25,7))); mk,s,v,R=tubo(c,lambda s:np.interp(s,[0,.2,.45,.8,1],[3.2,4.6,5.6,6,5.4])); mk&=~((s>.88)&(abs(v)<.2)); f.poe(mk,ROSA,1.6-v*1.6,red(R,v),'#5e2229',.6); podre(f,mk&(s<.42),s,v,R,4,.62)
    f.poe(mk&(s<.06),CARNE,1,red(R,v)+.5,'#3f141a',.4); f.poe(mk&(s>.46)&(s<.56),VERDE,1-v,red(R,v),'#2c3d17',.5); f.poe(mk&(s>=.56),CASCO,1.4-v*1.4,red(R,v)+1.2,'#0f0e0d',.3); return f.fim()
# ---------------------------------------------------------------- Tentáculo
def gomos(f,c,r,n,pal=BRANCO,esc='#6f6874',vent=0,d0=0):
    mk,s,v,R=tubo(c,r); fr=(s*n)%1; f.poe(mk,pal,1.5-v*1.3+(fr<.22)*1.7-(fr>.8)*.4,red(R,v),esc,.3)
    if vent: f.poe(mk&(v*vent>.25)&(v*vent<.85)&(abs(fr-.55)<.24)&(s<.85),['#c98b96','#a9667a'],.4,red(R,v)+.8,esc,.4)
def cabo(f,a,b,r=2.1,n=5): mk,s,v,R=tubo(np.array(bez(a,b)),lambda s:r+.7*((s<.12)|(s>.9))); f.poe(mk,COURO,1.3-v*1.2+((s*n*2).astype(int)%2)*.9,red(R,v)+.6,'#2b130a')
def ten_a():     # chicote enrolado em voltas
    f=Fig(); c=np.concatenate([bez((10,21.5),(13,8),(20,1.5),(26.5,4),n=300),bez((26.5,4),(32,7),(28,16),(21,14.5),n=300),bez((21,14.5),(13,12.5),(17,4.5),(22.5,9.5),n=200),bez((22.5,9.5),(27,14),(20,21),(28.5,27.5),n=300)]); n=len(c); r=np.interp(np.arange(n)/n,[0,.5,.85,1],[1.9,1.5,1.1,.6]); L_=np.cumsum(np.r_[0,np.hypot(*np.diff(c,axis=0).T)])/4.2; dono=np.full((32,32),-1)
    for k in range(n-1,-1,-1):      # da ponta para o cabo: a volta de cima passa por cima da de baixo, com contorno
        d=np.hypot(XX-c[k,0],YY-c[k,1])
        for y,x in zip(*np.where((d<r[k]+.95)&(d>=r[k])&((dono<0)|(dono>k+110)))): f.px('#6f6874',(x,y),g=2,esc=''); dono[y,x]=k+111
        for y,x in zip(*np.where(d<r[k])): q=((x+.5-c[k,0])*.5+(y+.5-c[k,1])*.8)/r[k]; f.px(BRANCO[int(np.clip(1+q*1.4+(1.7 if L_[k]%1<.25 else 0),0,3))],(x,y),g=2.5+r[k],esc=''); dono[y,x]=k
    cabo(f,(3.4,28.8),(10.4,21.4),2.1,5); return f.fim()
def ten_b():     # tentáculo fino em S, com gomos e ventosas discretas
    f=Fig(); c=np.concatenate([bez((9,23),(15,18),(9,9),(17,8.5)),bez((17,8.5),(24,8),(20,15.5),(25,15.5)),bez((25,15.5),(30,15.5),(29.6,8),(27,3.2))]); gomos(f,c,lambda s:np.interp(s,[0,.5,.85,1],[2.9,2.4,1.6,.8]),13,vent=-1); cabo(f,(3.4,28.6),(9.6,22.4),2.2,4); return f.fim()
def ten_c():     # açoite: cabo de couro e quatro tentáculos curtos
    f=Fig()
    for p in(((12.5,19.5),(9,13),(3.5,12),(5,4)),((13,19),(12,11),(17,9),(13.5,2.2)),((13.4,19),(18,13),(20,10),(25,4)),((13,19.6),(20,18),(23,21.5),(29,14.5))): gomos(f,np.array(bez(*p)),lambda s:np.interp(s,[0,.7,1],[2.0,1.6,.8]),7)
    cabo(f,(3.4,28.6),(12.6,19.4),2.1,6); mk=np.hypot(XX-13,YY-19)<3.1; f.poe(mk,['#c4616a','#9c4450','#74303c'],np.clip((XX-11)*.4,0,2),6,'#4f1c24',.5); return f.fim()
def vox(fg,cb,esc,rx,vira=False,ry=0): q=P('mao',(-1,9,0),(rx,ry,0),voxel(fg,cb,vira)); q['s']=esc; return q
OPC=dict(
 cajado=('Cajado do Esqueleto Wither (só o ícone muda)',cajado,[('A','cabeça de três quartos: rosto, topo e lado',caj_a,None),('B','cabeça de frente, menor, e cabo comprido',caj_b,None),('C','o próprio modelo 3D no lugar do ícone',None,None)]),
 bracao=('Bração Podre',bracao,[('A','Manopla: veste a mão, o soco é dele',bra_a,bra_a3),('B','Braço menor, dobrado, segurado pelo osso',bra_b,lambda:vox(bra_b(),(7,24),.55,12)),('C','Clava: o punho com casco num osso comprido',bra_c,lambda:vox(bra_c(),(7,24),.62,14))]),
 tentaculo=('Tentáculo de Ghast',tentaculo,[('A','Chicote comprido, com uma laçada',ten_a,lambda:vox(ten_a(),(6,25),.52,24)),('B','Fino, com gomos e ventosas discretas',ten_b,lambda:vox(ten_b(),(6,25),.62,16)),('C','Açoite: cabo de couro e quatro tentáculos',ten_c,lambda:vox(ten_c(),(7,24),.6,16))]))
def solto(ps,l,y): return foto(ps,y,cabe(ps,l,(y,),m=12),l)
def prancha():
    m=14; cw=478; ch=590; W=4*(cw+m)+m; im=Image.new('RGB',(W,150+3*(ch+58)),G.ESC); d=ImageDraw.Draw(im); G.texto(d,(m,10),'Itens refeitos: 3 opções de cada, com o atual ao lado',30); d.rectangle((m,56,W-m-1,136),fill=(198,198,198)); x=m+12
    bl=TX['i_blaze_rod']; ds=TX['i_diamond_sword']; bn=TX['i_bone']
    G.texto(d,(x,60),'No tamanho normal, entre itens do Minecraft: atual, A, B, C de cada um',15,(50,50,50),False)
    for k,(t,at,ops) in OPC.items():
        for a in [dict(cajado=bl,bracao=bn,tentaculo=ds)[k],at()[0]]+[o[2]()[0] if o[2] else caj_c32 for o in ops]: G.casa(im,x,88,a,32); x+=46
        x+=60
    for r,(k,(t,at,ops)) in enumerate(OPC.items()):
        Y=150+r*(ch+58); d=ImageDraw.Draw(im); G.texto(d,(m,Y+4),t,26,(120,230,140)); Y+=44
        for i,(n,fr,ic,tri) in enumerate([('ATUAL','o que ele já viu',at,lambda:namao(k))]+ops):
            X_=m+i*(cw+m); d=ImageDraw.Draw(im); d.rectangle((X_,Y,X_+cw,Y+ch),fill=(52,58,68)); G.texto(d,(X_+10,Y+6),n,24,(255,170,120) if i==0 else (255,210,90)); G.texto(d,(X_+(110 if i==0 else 44),Y+12),fr,16,(225,225,225),False)
            if ic: a=ic()[0]; G.casa(im,X_+16,Y+48,a,256); G.casa(im,X_+300,Y+48,a,96); G.casa(im,X_+300,Y+166,a,32)
            else: G.casa(im,X_+16,Y+48,caj_c256,256); G.casa(im,X_+300,Y+48,caj_c96,96); G.casa(im,X_+300,Y+166,caj_c32,32)
            q=(tri or (lambda:namao('cajado')))(); l=(224,254); j=jogador(q)
            if n=='A' and k=='bracao': j[0]['f'][0]['r']=(-55,0,3)
            y=30 if k=='cajado' or(k=='bracao' and n=='A') else 60; im.paste(solto([dict(q,p=(0,0,0))],l,60 if k!='cajado' else 30),(X_+10,Y+326)); im.paste(solto(j,l,-60 if 0 else y if k=='cajado' else 40),(X_+244,Y+326))
    im.save(f'{AQUI}/itens-refeitos.png')
def _c(l): a=caj_3d(l); b=np.array(FUNDO); alfa=np.where(abs(a[...,:3].astype(int)-b).sum(2)>12,255,0); return np.dstack([a[...,:3],alfa]).astype(float)
if __name__=='__main__': caj_c32,caj_c96,caj_c256=[_c(l) for l in(32,96,256)]; prancha()
