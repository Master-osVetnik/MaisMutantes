#!/usr/bin/env python3
"""Gera as pranchas da rodada. Uso: nice -n 15 python gerar27.py [nomes]   (precisa de numpy e PIL; só lê o client.jar do Minecraft)"""
from base27 import *
import modelos27 as M, nether5
def tira(sel): return not sel or sel
sel=set(sys.argv[1:]); quer=lambda n: not sel or n in sel
ESC=(39,44,52); PAN=FUNDO
def texto(d,xy,s,t=22,c=(255,255,255),n=True): d.text(xy,s,font=fonte(t,n),fill=c); return d.textlength(s,font=fonte(t,n))
def cola(im,ps,x,y,L,yaw,e,**k): im.paste(foto(ps,yaw,e,L,**k),(x,y))
BICHOS=dict(piglin=('Piglin',O['piglin'],M.barbaro(),'Bárbaro aprovado, com os olhos ajustados (só para comparar o porte)',M.PIG,M.PIG_ID),
    blaze=('Blaze',O['blaze'],nether5.N['blaze'],'Desenho atual',M.BLZ,M.BLZ_ID),ghast=('Ghast',O['ghast'],nether5.N['ghast'],'Desenho atual',M.GHA,M.GHA_ID),
    magma=('Cubo de Magma',O['magma'],nether5.N['magma'],'Desenho atual',M.MAG,M.MAG_ID),strider=('Strider',O['strider'],nether5.N['strider'],'Desenho atual',M.STR,M.STR_ID))
def prancha(k):
    nome,jogo,atual,rot_,ops,ids=BICHOS[k]; L=(480,440); m=20; W=3*L[0]+4*m; faixa=52
    e=min([cabe(x,L) for x in(jogo,atual,*ops.values())]); H=74+4*(L[1]+faixa+14)+10; im=Image.new('RGB',(W,H),ESC); d=ImageDraw.Draw(im)
    texto(d,(m,18),nome+' Mutante: 3 opções novas',32); s='todos na mesma escala'; texto(d,(W-m-d.textlength(s,font=fonte(20,False)),28),s,20,(180,190,200),False)
    y=74; texto(d,(m,y+12),nome+' do jogo',24,(255,210,90)); texto(d,(2*m+L[0],y+12),rot_,24 if k!='piglin' else 22,(255,210,90)); y+=faixa
    cola(im,jogo,m,y,L,35,e); cola(im,atual,2*m+L[0],y,L,0,e); cola(im,atual,3*m+2*L[0],y,L,35,e); y+=L[1]+14
    for q in 'abc':
        x=m+texto(d,(m,y+10),q.upper(),30,(120,230,140))+14; texto(d,(x,y+13),ids[q],24); y+=faixa
        for i,a in enumerate((0,35,205)): cola(im,ops[q],m+i*(L[0]+m),y,L,a,e)
        y+=L[1]+14
    im.save(f'{AQUI}/{k}-3-opcoes.png')
def resumo():
    L=(400,380); m=16; tw=150; W=tw+4*L[0]+5*m; H=70+5*(L[1]+m)+10; im=Image.new('RGB',(W,H),ESC); d=ImageDraw.Draw(im); texto(d,(m,16),'Mutantes do Nether: todas as opções',32)
    for i,t in enumerate(('Do jogo','A','B','C')): texto(d,(tw+m+i*(L[0]+m),24),t if i else '',26)
    y=70
    for k,(nome,jogo,_,_,ops,ids) in BICHOS.items():
        yy=y+L[1]//2-34
        for p in nome.split(' de '): texto(d,(m,yy),p if p!='Magma' else 'de Magma',24); yy+=32
        LL=(L[0],L[1]); e=min(cabe(x,(L[0]-10,L[1]-50),(35,)) for x in(jogo,*ops.values()))
        for i,(r,ps) in enumerate((('Do jogo',jogo),*[(q.upper()+': '+ids[q].split(':')[0] if ':' in ids[q] else q.upper()+': '+dict(a='peito',b='costas',c='pernas')[q],ops[q]) for q in 'abc'])):
            x=tw+m+i*(L[0]+m); cola(im,ps,x,y,LL,35,e,centro=None); texto(d,(x+10,y+8),r,22,(255,210,90) if i==0 else (255,255,255))
        y+=L[1]+m
    ImageDraw.Draw(im).rectangle((tw+m,16,W,62),fill=ESC); texto(d,(m,16),'Mutantes do Nether: todas as opções',32)
    im.save(f'{AQUI}/resumo.png')
# ------------------------------------------------ parte 1
REP=dict(corpo=(26,0,-6),dir_=(-52,0,8),esq=(-58,0,-10),cab=(-18,0,12),pun=25,passo=0)
def pose(**k): return {**REP,**k}
# (quadros até a próxima pose, pose)
ESPADA=[('Parado',6,REP),('Levanta a espada',5,pose(corpo=(8,-22,-4),dir_=(-168,0,-10),esq=(-20,0,-14),cab=(-4,18,8),pun=55,passo=6)),('Segura',2,pose(corpo=(6,-24,-4),dir_=(-172,0,-10),esq=(-18,0,-14),cab=(-2,20,8),pun=58,passo=6)),
    ('Corta para baixo',3,pose(corpo=(40,18,-6),dir_=(-88,0,-14),esq=(-34,0,-22),cab=(-32,-12,8),pun=45,passo=14)),('Fim do golpe',5,pose(corpo=(46,24,-6),dir_=(-54,0,-22),esq=(-34,0,-24),cab=(-38,-18,8),pun=38,passo=16))]
BRACAO=[('Parado',6,REP),('Ergue o bração',6,pose(corpo=(2,10,8),esq=(-172,0,-4),dir_=(-16,0,18),cab=(0,-6,-2),passo=6)),('Segura',3,pose(corpo=(-2,10,10),esq=(-178,0,-2),dir_=(-12,0,20),cab=(4,-6,-4),passo=6)),
    ('Desce',2,pose(corpo=(44,2,-4),esq=(-120,0,2),dir_=(-20,0,24),cab=(-36,0,8),pun=-5,passo=14)),('Pancada no chão',6,pose(corpo=(62,0,-6),esq=(-84,0,6),dir_=(-34,0,30),cab=(-52,0,10),pun=-20,passo=20))]
def mist_(a,b,t): t=t*t*(3-2*t); return {k:(a[k] if k in("par","ag") else tuple(x+(y-x)*t for x,y in zip(a[k],b[k])) if isinstance(a[k],tuple) else a[k]+(b[k]-a[k])*t) for k in a}
def quadros(seq): return [mist_(seq[i][2],seq[(i+1)%len(seq)][2],j/seq[i][1]) for i in range(len(seq)) for j in range(seq[i][1])]
def moldura(ls,yaw):
    b=[limites(m,yaw) for m in ls]; mn=np.min([x[0] for x in b],0); mx=np.max([x[1] for x in b],0); return ((mn[0]+mx[0])/2,(mn[1]+mx[1])/2),(mx-mn)[:2]
def anima(nome,seq,yaw,titulo,f=M.zumbi):
    ms=[f(**q) for q in quadros(seq)]; ch=[f(**q[2]) for q in seq]; c,t=moldura(ms,yaw); L=(520,500); e=min((L[0]-20)/t[0],(L[1]-20)/t[1]); fs=[foto(m,yaw,e,L,centro=c) for m in ms]
    pal=Image.new('RGB',(L[0]*3,L[1])); [pal.paste(fs[i],(j*L[0],0)) for j,i in enumerate((0,len(fs)//2,len(fs)-3))]; pal=pal.quantize(255,dither=0)
    fs=[f.quantize(palette=pal,dither=0) for f in fs]; fs[0].save(f'{AQUI}/{nome}.gif',save_all=True,append_images=fs[1:],duration=60,loop=0,disposal=1)
    m=14; n=len(ch); l=(360,350); e=min((l[0]-14)/t[0],(l[1]-14)/t[1]); im=Image.new('RGB',(n*(l[0]+m)+m,l[1]+96),ESC); d=ImageDraw.Draw(im); texto(d,(m,10),titulo,24)
    for i,q in enumerate(ch): cola(im,q,m+i*(l[0]+m),82,l,yaw,e,centro=c); texto(d,(m+i*(l[0]+m),50),f'{i+1}. {seq[i][0]}',20,(255,210,90))
    return im
def parte1():
    L=(440,430); m=16; antes_z=N2.M['zumbi']; W=4*(L[0]+m)+m; bl=[]
    for tit,ls,lab in(('Piglin Bárbaro: os olhos',[M.barbaro(False,False),M.barbaro(True,False)],('ANTES','DEPOIS')),('Piglin Zumbi: braços trocados',[antes_z,M.zumbi()],('ANTES','DEPOIS'))):
        e=min(cabe(x,L,(0,35,-35,205)) for x in ls); im=Image.new('RGB',(W,56+2*(L[1]+44)),ESC); d=ImageDraw.Draw(im); texto(d,(m,10),tit,30); y=56
        for r,ps in zip(lab,ls):
            texto(d,(m,y+8),r,22,(255,170,120) if r=='ANTES' else (120,230,140)); y+=38
            for i,a in enumerate((0,35,-35,205)): cola(im,ps,m+i*(L[0]+m),y,L,a,e)
            y+=L[1]+6
        bl.append(im)
        if 'Bárbaro' in tit:     # de perto: só o rosto
            l=(W-3*m)//4; im=Image.new('RGB',(W,430),ESC); d=ImageDraw.Draw(im); texto(d,(m,8),'O rosto de perto (sem os machados na frente)',24)
            for i,(ps,a) in enumerate(((ls[0],0),(ls[1],0),(ls[1],35),(ls[1],80))):
                cab=ps[0]['f'][0]; c2=[P('c',(0,-17,3),(21,0,0),[],[cab])]; texto(d,(m+i*(L[0]+m),44),'antes, de frente' if i==0 else ('depois, de frente','depois, três quartos','depois, de lado')[i-1],20,(255,170,120) if i==0 else (120,230,140)); cola(im,c2,m+i*(L[0]+m),76,(L[0],340),a,14)
            bl.append(im)
    bl.append(anima('piglin-zumbi-ataque-espada',ESPADA,-62,'Ataque 1: golpe com a espada')); bl.append(anima('piglin-zumbi-ataque-bracao',BRACAO,35,'Ataque 2: pancada com o bração'))
    im=Image.new('RGB',(max(b.width for b in bl),sum(b.height for b in bl)),ESC); y=0
    for b in bl: im.paste(b,(0,y)); y+=b.height
    im.save(f'{AQUI}/parte1-barbaro-e-zumbi.png')
GOLPE=[('Parado',6,dict(corpo=(21,0,0),braco=(-46,-14),pun=(20,34),cab=(0,5,-8))),('Ergue os machadões',6,dict(corpo=(6,0,0),braco=(-108,12),pun=(36,-16),cab=(0,3,-6))),('Segura',3,dict(corpo=(3,0,0),braco=(-112,14),pun=(36,-16),cab=(0,3,-6))),
    ('Desce',2,dict(corpo=(32,0,0),braco=(-88,-4),pun=(40,6),cab=(0,5,-8))),('Fim do golpe',6,dict(corpo=(38,0,0),braco=(-62,-10),pun=(40,24),cab=(0,5,-9)))]
PUN=dict(a=(20,34),b=(28,34),c=(44,34))     # inclinação da arma na mão: a lâmina olha para a frente e o rosto fica livre
def jogador(ag):     # Steve com o machadão na mão, para ver o tamanho de item
    s='steve'; return [P('c',(0,0,0),(0,0,0),[B(s,(0,0),-4,-8,-4,8,8,8),B(s,(16,16),-4,0,-2,8,12,4)],[P('bd',(-5,2,0),(-28,0,3),[B(s,(40,16),-3,-2,-2,4,12,4)],[M.machadao(ag,-1,9,20,0,.72)]),P('be',(5,2,0),(8,0,-3),[B(s,(32,48),-1,-2,-2,4,12,4)])]),P('pd',(-1.9,12,0),(6,0,0),[B(s,(0,16),-2,0,-2,4,12,4)]),P('pe',(1.9,12,0),(-6,0,0),[B(s,(16,48),-2,0,-2,4,12,4)])]
def casa(im,x,y,a,n):   # casa do inventário com o ícone; n: pontos da tela por casa de 16
    k=n//16; d=ImageDraw.Draw(im); d.rectangle((x-k,y-k,x+n+k-1,y+n+k-1),fill=(139,139,139)); d.rectangle((x-k,y-k,x+n+k-1,y-1),fill=(55,55,55)); d.rectangle((x-k,y-k,x-1,y+n+k-1),fill=(55,55,55)); d.rectangle((x-k,y+n,x+n+k-1,y+n+k-1),fill=(255,255,255)); d.rectangle((x+n,y-k,x+n+k-1,y+n+k-1),fill=(255,255,255))
    i=Image.fromarray(a.astype(np.uint8)).resize((n,n),0); im.paste(i,(x,y),i)
def machadoes():
    import machadoes27 as H; L=(420,420); m=16; col=6; W=col*(L[0]+m)+m; bl=[]; quem={q:M.barbaro(par=H.PARES[q],pun=PUN[q]) for q in 'abc'}; e=min(cabe(x,L,(0,35,-35,90)) for x in quem.values())
    im=Image.new('RGB',(W,100),ESC); d=ImageDraw.Draw(im); texto(d,(m,12),'Machadões do Piglin Bárbaro: 3 opções (arma dele e item que ele solta)',32)
    for i,t in enumerate(('Frente','Três quartos','Três quartos, outro lado','De lado','Em 3D e na mão do jogador','Ícone no inventário')): texto(d,(m+i*(L[0]+m),64),t,21,(255,210,90))
    bl.append(im)
    for q in 'abc':
        im=Image.new('RGB',(W,L[1]+58),ESC); d=ImageDraw.Draw(im); x=m+texto(d,(m,8),q.upper(),30,(120,230,140))+14; texto(d,(x,12),H.ID[q],24); y=48; cx=lambda i:m+i*(L[0]+m)
        for i,a in enumerate((0,35,-35,90)): cola(im,quem[q],cx(i),y,L,a,e)
        ps=H.PARES[q]; dif=q=='c'; x0=cx(4); mw=L[0]//2; ImageDraw.Draw(im).rectangle((x0,y,x0+L[0]-1,y+L[1]-1),fill=PAN); vis=ps if dif else ps[:1]
        for i,ag in enumerate(vis):
            solo=V3(H.peca(ag)); l=(mw,L[1]//len(vis)); cola(im,solo,x0,y+i*l[1],l,62,min(5.2 if not dif else 4.2,cabe(solo,l,(62,),m=14)))
            j=jogador(ag); cola(im,j,x0+mw,y+i*l[1],l,-50,cabe(jogador(ps[0]),l,(-50,),m=14))
        x0=cx(5); ImageDraw.Draw(im).rectangle((x0,y,x0+L[0]-1,y+L[1]-1),fill=(198,198,198)); fila=[TX['golden_axe'],TX['netherite_axe']]+[ag[0] for ag in vis]
        texto(d,(x0+14,y+10),'tamanho normal',18,(50,50,50),False)
        for i,a in enumerate(fila): casa(im,x0+20+i*42,y+42,a,32)
        texto(d,(x0+14,y+88),'ampliado: ouro, netherita e o nosso' if not dif else 'ampliado: ouro, netherita, Duplo e Gancho',18,(50,50,50),False)
        for i,a in enumerate(fila): casa(im,x0+30+(i%2)*190,y+122+(i//2)*148,a,128)
        bl.append(im)
    bl.append(anima('barbaro-ataque-machadoes',[(t,n,{**k,'par':H.PARES['a']}) for t,n,k in GOLPE],40,'Golpe com os dois machadões (mostrado com a opção A)',M.barbaro))
    im=Image.new('RGB',(W,sum(b.height for b in bl)),ESC); y=0
    for b in bl: im.paste(b,(0,y)); y+=b.height
    im.save(f'{AQUI}/barbaro-machadoes.png')
def V3(c): return [P('m',(0,0,0),(0,0,0),c)]
if __name__=='__main__':
    for k in BICHOS:
        if quer(k): prancha(k); print(k)
    if quer('parte1'): parte1(); print('parte1')
    if quer('machadoes'): machadoes(); print('machadoes')
    if quer('resumo'): resumo(); print('resumo')
