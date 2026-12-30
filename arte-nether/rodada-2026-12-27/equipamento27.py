"""Equipamento do Nether (27/12/2026): Manoplas novas, Elmo de Presas, acessórios vestidos, Tentáculo B e Cajado C finais. Cores nossas; só o boneco e o cajado leem texturas do jogo."""
from refeitos27 import *
import modelos27 as M
PELE=['#e6a883','#cf8867','#b06a50','#8a4a39']; BASALTO=['#6b6872','#4b4952','#35333b','#25232a']; BRASA=['#fff0a0','#ffb63c','#f07a18','#c94a0c']; OURO=['#fff29a','#fbd23c','#e0a020','#a8670f']
m_=lambda pal,s=1:liso(*pal,sem=s)
# ================================================================ TENTÁCULO B, com as ventosas mais visíveis
def ten_final():
    f=Fig(); c=np.concatenate([bez((9,23),(15,18),(9,9),(17,8.5)),bez((17,8.5),(24,8),(20,15.5),(25,15.5)),bez((25,15.5),(30,15.5),(29.6,8),(27,3.2))]); r=lambda s:np.interp(s,[0,.5,.85,1],[2.9,2.4,1.6,.8]); gomos(f,c,r,13)
    mk,s,v,R=tubo(c,r); n=9
    for i in range(n):      # uma ventosa por gomo: um ponto escuro com um claro ao lado, na barriga
        k=int((i+.55)/n*.84*len(c)); q=c[min(k+3,len(c)-1)]-c[max(k-3,0)]; q/=np.hypot(*q); p=c[k]+np.array([-q[1],q[0]])*r(k/len(c))*.62; x,y=int(p[0]),int(p[1]); dx=int(np.sign(q[0])) if abs(q[0])>abs(q[1]) else 0; dy=0 if dx else int(np.sign(q[1]))
        if mk[y,x]: f.px('#c04c6a',(x,y),esc='')
        if i<7 and mk[y+dy,x+dx]: f.px('#e8819b',(x+dx,y+dy),esc='')
    cabo(f,(3.4,28.6),(9.6,22.4),2.2,4); return f.fim()
# ================================================================ CAJADO C: o modelo 3D no inventário
GIRO=(12,30,45)      # a posição aprovada (12,30,38), só virada para a diagonal da casa
def giro_gui(): return rot((10,0,0))@rot(GIRO)
def cajado_gui(l,ss=6,luz=True):
    q=cajado3d()
    for b in q: b['luz']=luz
    ps=[P('x',(0,0,0),giro_gui(),q)]; mn,mx=limites(ps,0,0); e=min(16/(mx[0]-mn[0]),16/(mx[1]-mn[1])); c=((mn[0]+mx[0])/2,(mn[1]+mx[1])/2)
    a=np.array(foto(ps,0,e*l/16*ss,(l*ss,l*ss),pitch=0,centro=c,ss=1)).astype(float); f=(abs(a-FUNDO).sum(2)>6).astype(float); b=lambda z:z.reshape(l,ss,l,ss,-1).mean((1,3)); al=b(f[...,None]); return np.dstack([b(a*f[...,None])/np.maximum(al,1e-6),al[...,0]*255]),e,c
def elmo_tex(q):     # camada comum de armadura (64x32), para quem não usar o relevo
    a=np.zeros((32,64,4)); g=np.random.default_rng(3); pal,fx=dict(a=(PELE,MARFIM),b=(OSSOW,OSSOW),c=(BASALTO,OURO))[q]; c=lambda p:cor(p[g.integers(0,3)])
    for y in range(8):
        for x in range(8,16): a[y,x]=c(pal)
    a[0:8,11:13]=[[c(BASALTO) for _ in range(2)] for _ in range(8)]
    for x in range(32):
        frente=8<=x<16; fim=3 if frente else 6
        for y in range(8,8+fim): a[y,x]=c(fx if y==10 else pal)
        if not frente and q=='c' and x in(6,7,16,17): a[14:16,x]=c(BASALTO)
    if q=='b': a[9,9:11]=a[9,13:15]=cor('#2b271f'); a[10,10]=a[10,13]=cor('#3a352c')
    for x in(6,17): a[11:14,x]=[c(MARFIM) for _ in range(3)]      # raiz da presa, dos lados
    return a
# ================================================================ MANOPLAS. Origem: eixo do braço (x=-1 do ombro); y como no braço; x negativo = lado de fora
def garra(n,p,segs,mat):
    q=None
    for i,(w,h,d,r) in reversed(list(enumerate(segs))): q=P(f'{n}{i}',p if i==0 else (0,segs[i-1][1]-.35,0),r,[K(mat(i),w,h,d,0,0,0)],[q] if q else [])
    return q
def man_b():     # punho fechado: carne só na mão, cascos nos nós dos dedos, dois ossos nus subindo pelo antebraço
    o=m_(OSSOW[:3],4); r=m_(ROSA[1:4],2); k=m_(CASCO,5); g=m_(VERDE,3); s=m_(CARNE,6)
    return [P('mao',(-1,0,0),(0,0,0),[K(r,6,4,6,-.75,7.4,0),K(g,6,1,6,-.75,6.6,0,inf=.12),K(s,5,1,5,-.45,5.9,0),
        *[K(k,2,3,2,-2.75,8.6+(i%2)*.3,-2.5+i*2.5,inf=.15) for i in range(3)],*[K(k,1.6,3,1.6,x,8.7,-3.1,inf=.1) for x in(-1.4,.9)],K(r,2,2,3,1.0,8.2,-2.4,inf=.05),
        K(o,1,6,1,-2.7,1.3,-1.4,inf=.12),K(o,1,6,1,-2.7,1.3,1.4,inf=.12),K(o,2,2,5,-2.6,.4,0,inf=.1)])]
def man_c():     # braçadeira: manga de carne podre costurada, dedos do jogador de fora, casco de escudo por fora
    o=m_(OSSOW[:3],4); r=m_(ROSA[1:4],2); k=m_(CASCO,5); g=m_(VERDE,3); s=m_(CARNE,6)
    def rasga_(f,w,h): a=g(f,w,h).copy(); a[-1,::2]=0; return a
    return [P('mao',(-1,0,0),(0,0,0),[K(r,5,5,5,-.45,2.6,0),K(rasga_,5,2,5,-.45,7.2,0,so=('frente','tras','dir','esq'),inf=.12),K(s,5,1,5,-.45,1.9,0,inf=.05),
        K(k,1,5,4,-3.4,2.6,0,inf=.2),K(k,1,2,2,-3.5,7.3,0,inf=.2),K(o,5,1,5,-.45,3.3,0,inf=.22),K(o,5,1,5,-.45,5.9,0,inf=.22),K(o,1,2,1,-4.1,2.9,-1),K(o,1,2,1,-4.1,2.9,1)])]
def man_d():     # garra: placas de osso por cima, como armadura, e o casco fendido em duas garras adiante da mão
    o=m_(OSSOW[:3],4); r=m_(ROSA[1:4],2); g=m_(VERDE,3); C=lambda i:m_([CASCO[:2],CASCO[1:3],CASCO[2:]][i],5+i)
    return [P('mao',(-1,0,0),(0,0,0),[K(r,5,6,5,-.45,2.6,0),K(g,5,1,5,-.45,8.4,0,inf=.14)],[*[P(f'pl{i}',(-2.55+.12*i,1.2+i*2.5,0),(0,0,17),[K(o,2,2,6,-.5,0,0,inf=.08),K(m_(OSSOW[2:],8),2,1,6,-.5,2.05,0,inf=-.02)]) for i in range(3)],
        garra('ga',(-2.7,8.8,-1.4),[(2,2.6,2.6,(-24,0,6)),(1.6,2.4,2,(-26,0,-8)),(1,2,1.2,(-26,0,-8))],C),garra('gb',(.95,8.8,-1.4),[(1.8,2.6,2.6,(-24,0,0)),(1.5,2.4,2,(-26,0,3)),(1,2,1.2,(-26,0,3))],C)])]
def borda(f,mk,pal,tom,g,esc,ru=.3,luz=False):      # peça com contorno próprio, mesmo por dentro da figura
    v=np.pad(mk,1); b=mk&~(v[:-2,1:-1]&v[2:,1:-1]&v[1:-1,:-2]&v[1:-1,2:]); f.poe(mk,pal,tom,g,'',ru,luz); f.poe(b,[esc],0,g,'')
def tb(f,pts,r,pal,esc,ru=.3,dg=0): mk,s,v,R=tubo(np.array(bez(*pts)),r if callable(r) else (lambda s:r+0*s)); borda(f,mk,pal,1.5-v*1.5,red(R,v)+dg,esc,ru); return mk,s,v,R
EO,ER,EK='#4f4c40','#5e2229','#0f0e0d'
def ic_b():
    f=Fig(); tb(f,((3,24),(12,15)),1.75,OSSOW,EO); tb(f,((8,29),(17,20)),1.75,OSSOW,EO)
    for x,y in((3,23.6),(7.6,28.6)): borda(f,np.hypot(XX-x,YY-y)<2.5,OSSOW,.7,5,EO)
    tb(f,((11,21),(14,18)),6.3,CARNE,'#3f141a'); tb(f,((13.5,18.5),(15,17)),6.9,VERDE,'#2c3d17')
    borda(f,np.hypot(XX-19.3,YY-12.7)<7.6,ROSA,np.clip(1.6+(XX-19+YY-13)*.16,0,4),9,ER,.5)
    for i,(x,y) in enumerate(((17.2,4.6),(22.6,7.2),(27.2,12.6))): borda(f,(np.hypot(XX-x,YY-y)<3.6),CASCO,np.clip(1.2+(XX-x+YY-y)*.35,0,3),11,EK,.2)
    for a,b in(((17.5,9.5),(15,13)),((21.6,12.4),(18.6,16))): mk,_,_,_=tubo(np.array(bez(a,b)),lambda s:.62+0*s); f.poe(mk,[ER],0,9,'')
    tb(f,((24,19.5),(19.5,17.8)),2.1,ROSA,ER,.3,2); return f.fim()
def ic_c():
    f=Fig(); mk,s,v,R=tb(f,((7.5,24.5),(22.5,9.5)),7.6,ROSA,ER,.6); n_=np.random.default_rng(14).random((16,16)).repeat(2,0).repeat(2,1); f.poe(mk&(n_>.8)&(abs(v)<.8),VERDE,1-v,red(R,v),'',.5)
    for a in(.27,.62):
        k=mk&(abs(s-a)<.052); f.poe(k,OSSOW,1.1-v*1.3,red(R,v)+1.5,'',.2); f.poe(mk&(abs(abs(s-a)-.075)<.022),[ER],0,red(R,v),'')
    d=(XX-23.6)+(YY-8.4); w=(XX-23.6)-(YY-8.4); e=(w/5.2)**2+(d/10)**2; borda(f,e<1.12,VERDE,np.clip(1+d*.12,0,2),8,'#2c3d17',.6); f.poe(e<.52,['#3f141a','#2a0c11'],np.clip(d*.2,0,1),5,'')      # a boca da manga, vazia: a mão sai por ali
    tb(f,((6.2,16.2),(14.6,7.8)),lambda s:np.interp(s,[0,.5,1],[2.6,3.7,2.2]),CASCO,EK,.25,4)
    for x,y in((6.6,10.4),(10,7)): tb(f,((x+1.6,y+1.6),(x-1.6,y-1.6)),lambda s:1.5-.8*s,OSSOW,EO)
    return f.fim()
def ic_d():
    f=Fig(); K_=lambda s:np.interp(s,[0,.45,1],[3.5,3.0,.7])
    tb(f,((18,16),(24,18),(29.6,15),(29.4,6.4)),K_,CASCO,EK,.25); tb(f,((15,13),(15,7),(18,2.4),(26.4,2.4)),K_,CASCO,EK,.25)
    tb(f,((5,27),(17,15)),5.2,ROSA,ER,.6); tb(f,((16,16),(18,14)),5.7,VERDE,'#2c3d17',.6)
    for i,(x,y) in enumerate(((13.8,11.8),(9.4,16.2),(5,20.6))):      # placas de osso, uma por cima da outra
        a=(XX-x)*.707-(YY-y)*.707; b=(XX-x)*.707+(YY-y)*.707; borda(f,(abs(a)<4)&(abs(b)<4.6-abs(a)*.25),OSSOW,np.clip(1+b*.4-a*.15,0,3),9,EO,.25)
    return f.fim()
def ic_c2():       # a C aprovada, com a mesma forma: só contorno mais escuro e mais contraste, para ler a 16 pontos
    a=ic_c()[0].copy(); m=a[...,3]>100; v=np.pad(m,1); fora=m&~(v[:-2,1:-1]&v[2:,1:-1]&v[1:-1,:-2]&v[1:-1,2:]); r,g,b=[a[...,i].astype(int) for i in range(3)]
    rosa=m&(r>g+55)&(r>120); verde=m&(g>r+15)&(g>b+20); osso=m&(abs(r-g)<22)&(r>150)&(b>120)
    c=a[...,:3].astype(float); c[rosa]=np.clip((c[rosa]-np.array([215,105,105]))*1.45+np.array([206,84,88]),0,255); c[verde]=c[verde]*np.array([.72,.86,.6]); c[osso]=np.clip((c[osso]-190)*1.3+222,0,255)
    esc=m&(r<110)&(r>g+30)&(g>25); c[esc]=(62,18,26); c[fora]=(26,9,13); a[...,:3]=c.astype(a.dtype); return a,None
MAN=dict(b=('Punho de casco: cascos nos nós, ossos nus no antebraço',ic_b,man_b),c=('Braçadeira: carne costurada, seus dedos ficam de fora',ic_c2,man_c),d=('Garra: placas de osso e o casco fendido adiante da mão',ic_d,man_d))
# ================================================================ ELMO DE PRESAS (origem: pescoço, a cabeça vai de y=-8 a 0)
def presa3(l,p,segs):
    q=None
    for i,(w,h,r) in reversed(list(enumerate(segs))): q=P(f'pr{l}{i}',(l*p[0],p[1],p[2]) if i==0 else (0,-segs[i-1][1]+.3,0),(r[0],r[1]*l,r[2]*l),[K(m_(MARFIM[max(0,i-1):i+3] if i else MARFIM[1:4],7+i),w,h,w,0,-h,0)],[q] if q else [])
    return q
def crista_(ps,fogo=True): return [K(m_(BASALTO,9),1.6,h,2.2,0,-9-h,z) for z,h in ps]+([K(m_(BRASA,10),1,h-.6,1,0,-9-h+.5,z+1.6,luz=True) for z,h in ps] if fogo else [])
def elmo_a():    # touca de couro do Hoglin, faixa de osso na testa, presas saindo dos lados
    c=m_(PELE,2); o=m_(MARFIM[1:4],3); e=m_(PELE[1:],4)
    return [P('elmo',(0,0,0),(0,0,0),[K(c,9,4,9,0,-9,0),K(c,9,3,5,0,-5,2),K(o,9,1,9,0,-5.8,0,inf=.3),*crista_(((-2.6,2.4),(0,1.8),(2.6,1.2)))],[presa3(l,(4.6,-3.9,-1.6),[(2.4,2.6,(20,0,62)),(2.1,2.8,(28,0,-34)),(1.6,2.6,(12,0,-30)),(1,1.8,(6,0,-22))]) for l in(-1,1)]+[P(f'or{l}',(l*4.5,-7.6,1.4),(0,0,l*28),[K(e,4,1,3,l*1.9,0,0)]) for l in(-1,1)])]
def elmo_b():    # crânio do Hoglin: o focinho de osso vira a aba, com as presas na ponta
    o=m_(OSSOW[:3],2); s=m_(['#3a352c','#4a4436'],3); E_=m_(BRASA[1:3],4)
    return [P('elmo',(0,0,0),(0,0,0),[K(o,9,4,9,0,-9,0),K(o,9,4,4,0,-5,2.5),K(o,6,2,5,0,-7.4,-6.6,inf=.1),K(o,7,1,2,0,-8.3,-4.6),*[K(s,1.4,1,1,x,-6.7,-8.75) for x in(-1.5,1.5)],*[K(s,2,1.6,1,x,-8.2,-4.25) for x in(-3.4,3.4)],*[K(E_,1,.7,1,x,-7.8,-4.4,luz=True) for x in(-3.4,3.4)],*crista_(((0,1.8),(2.6,1.3)))],[presa3(l,(3.0,-6.3,-7.4),[(2,2.4,(16,0,58)),(1.7,2.5,(4,0,-40)),(1.2,2.2,(-6,0,-26))]) for l in(-1,1)])]
def elmo_c():    # elmo de guerra: basalto com faixa de ouro, proteção no queixo de onde sobem as presas, crista até a nuca
    b=m_(BASALTO[1:],2); o=m_(OURO[1:],3)
    return [P('elmo',(0,0,0),(0,0,0),[K(b,9,4,9,0,-9,0),K(b,9,5,5,0,-5,2.1),K(o,9,1,9,0,-5.9,0,inf=.3),*[K(b,1,5,4,l*4.6,-5,-2.2,inf=.1) for l in(-1,1)],*[K(o,1,1,4,l*4.7,-.6,-2.2,inf=.18) for l in(-1,1)],*crista_(((-3,2.6),(-.4,2.8),(2.2,2.4),(4.4,1.4)))],[presa3(l,(5.4,-1.2,-3.0),[(2.2,2.6,(58,0,44)),(1.9,2.8,(-34,0,-22)),(1.4,2.6,(-20,0,-22)),(.9,1.6,(-12,0,-12))]) for l in(-1,1)])]
def ic_elmo(q):
    f=Fig(); D=(np.hypot((XX-16)/9.2,(YY-17)/10.5)<1)&(YY<20)|(abs(XX-16)<9.2)&(YY>=17)&(YY<24.5); t=np.clip((XX-8)/5,0,3)
    pal,esc=dict(a=(PELE,'#54281d'),b=(OSSOW,'#4f4c40'),c=(BASALTO,'#121015'))[q]
    for x,h in((16,3.2),(12.6,2),(19.4,2)): borda(f,(abs(XX-x)<1.9)&(YY>7.6-h-(0 if x==16 else -1.6))&(YY<11),BASALTO,np.clip((XX-x+1.5),0,3),3,'#121015',.3)
    f.poe((abs(XX-16)<1)&(YY>6)&(YY<8),BRASA,1.5,4,'',.6,True)
    base=D&~((abs(XX-16)<5.2)&(YY>20)); borda(f,base,pal,t,7,esc,.45)
    if q=='a': borda(f,(abs(XX-16)<10)&(YY>15.8)&(YY<20.2),MARFIM,np.clip((XX-6)/5,0,4),9,'#6b5b2c',.3)
    if q=='c':
        borda(f,(abs(XX-16)<10)&(YY>15.8)&(YY<19.2),OURO,np.clip((XX-7)/5,0,3),9,'#6e3c08',.3); borda(f,(abs(abs(XX-16)-7.6)<2.4)&(YY>18.5)&(YY<28.5),BASALTO,t,8,'#121015',.4)
    if q=='b':
        for x in(10.6,21.4): f.poe(np.hypot(XX-x,YY-14.5)<2.1,['#2b271f'],0,6,''); f.px('#ffb63c',(int(x),14),luz=True)
        borda(f,(abs(XX-16)<4.6)&(YY>14.8)&(YY<21.6),OSSOW,np.clip((XX-12)/2.6,0,3),12,'#4f4c40',.3); f.px('#2b271f',(14,19),(17,19),esc='')
    y0=dict(a=20,b=19.4,c=26)[q]; dx=dict(a=8.8,b=4.8,c=9.4)[q]; top=dict(a=9,b=9.4,c=12.6)[q]
    for l in(-1,1): X_=16+l*dx; tb(f,((X_,y0),(X_+l*(6 if q!='b' else 7),y0+1.4),(16+l*15,y0-4),(16+l*(13.4 if q!='b' else 12.4),top)),lambda s:np.interp(s,[0,.4,1],[2.3,2.15,.75]),MARFIM,'#6b5b2c',.2,3)
    return f.fim()
ELMO=dict(a=('Touca de couro: faixa de osso, orelhas e presas dos lados',elmo_a),b=('Crânio: o focinho de osso é a aba, presas na ponta',elmo_b),c=('Elmo de guerra: basalto e ouro, presas subindo do queixo',elmo_c))
# ================================================================ ACESSÓRIOS NO CORPO
def colar():     # origem: corpo. O osso pequeno num cordão, com a chama azul
    c=m_(COURO,2); o=m_(OSSOW[:3],3); a=m_(ALMA[:3],4)
    f=[P(f'cd{l}',(l*3.3,.15,-2.35),(0,0,l*33),[K(c,.8,5.2,.6,0,0,0)]) for l in(-1,1)]
    return P('colar',(0,0,0),(0,0,0),[K(c,7.4,.8,.6,0,.1,2.35)],f+[P('osso',(0,4.4,-2.6),(0,0,28),[K(a,2.6,2.6,.5,0,.5,.18,luz=True),K(a,1.4,1.4,.5,.5,-.8,.18,luz=True),K(o,1.1,3.4,.9,0,.1,0),K(o,2.2,1,1.1,0,3.1,0),K(o,1.9,.9,1.1,0,-.4,0),K(m_(ROSA[1:3],5),1.4,.8,1.1,0,1.4,0)])])
def ic_colar():  # o mesmo osso, menor, pendurado no cordão
    f=Fig()
    for l in(-1,1): tb(f,((16+l*1.5,17),(16+l*6,14),(16+l*12.5,8),(16+l*9.5,2.6)),1.35,COURO,'#2b130a',.5)
    tb(f,((6.6,2.8),(12,.9),(20,.9),(25.4,2.8)),1.3,COURO,'#2b130a',.5)
    mk,s,v,R=tubo(bez((16,28),(8,22),(13,17),(11.5,9.5)),lambda s:np.interp(s,[0,.35,1],[3,5.4,.6])); f.poe(mk&(YY>11),ALMA,1.2+abs(v)*2.2,1.6,'#0d6d80',.35,True); mk,s,v,R=tubo(bez((17,28),(25,22),(20,17),(22,12)),lambda s:np.interp(s,[0,.35,1],[3,5,.6])); f.poe(mk,ALMA,1.2+abs(v)*2.2,1.6,'#0d6d80',.35,True)
    tb(f,((12.4,27.4),(19.6,17.4)),2.1,OSSOW,'#4f5a58',.25,2)
    for x,y in((10.4,25.8),(13.8,28.6),(18.4,16),(21.4,18.2)): borda(f,np.hypot(XX-x,YY-y)<2.4,OSSOW,np.clip(1+(XX-x)*.4,0,3),5,'#4f5a58',.2)
    tb(f,((12.4,27.4),(19.6,17.4)),1.25,OSSOW,OSSOW[1],.3,3); mk,s,v,R=tubo(np.array(bez((14.6,24.4),(17.2,20.8))),lambda s:2.2+0*s); f.poe(mk,['#ff9c98','#e87078','#c14f5c'],1-v,5,'',.5); return f.fim()
def roda_costas(aberta=False,q=0):
    e=.98 if aberta else .36; z=12.6 if aberta else 2.95; y=5.2 if aberta else 5.6; k=m_(['#5a3038','#40212a','#2c161c'],2); v=P('roda',(0,y,z),(0,90,0),voxel(roda(q),(16,15.5))); v['s']=e
    return P('costas',(0,0,0),(0,0,0),[K(k,3,3,z-3.6,0,y-1.5,2+(z-3.6)/2)] if aberta else [K(k,2,2,.6,0,y-1,2.3)],[v])
def cinto(q=0):
    c=m_(COURO,3); k=m_(['#5a1a12','#3a0f0c','#240908'],4); a=m_(BRASA[:3],5); L=.25*(q%2)
    return P('cinto',(0,0,0),(0,0,0),[K(c,8,1.5,4,0,10.1,0,inf=.32)],[P('nucleo',(0,10.8,-2.9),(0,0,0),[K(k,3.6,1.3,1.4,0,-2.1-L,0),K(k,4,1.1,1.6,0,-.45,0),K(k,3.2,.9,1.4,0,1.15+L,0),K(a,3,3,1,0,-1.4,0,luz=True),*[K(a,.9,.6,.3,x,-1.75-L,-.68,luz=True) for x in(-.9,.9)]])])
def botas3(l):   # as botas aprovadas, afastadas o bastante para um pé não entrar no outro
    rr=m_(['#a13d3d','#bd5148','#8f3437'],2); cz=m_(['#5a5458','#403b40','#4c464a'],3); mg=m_(['#ffd76a','#f58a1f','#c9480d','#f58a1f'],4); vd=m_(['#1f9a8c','#13706c','#23a596'],5); pe=m_(['#f3e6d6','#c9a99a'],6); b=lambda mt,h,d,y,z,i,**k:K(mt,4,h,d,l*(i+.12),y,z,inf=i,**k)
    return [b(rr,4,4,5.6,0,.5),b(vd,1,4,4.6,0,.8),b(cz,2,5,9.4,-.5,.62),b(mg,1,5,11.6,-.5,.64,luz=True)]+[K(pe,2,1,1,l*3.75,6.2+i*1.7,z,inf=-.25) for i,z in enumerate((-1,1))]
def pessoa(elmo=None,man=None,col=False,rod=None,nuc=False,bot=False,dir_=None,esq=None,passo=5,br=(-30,-22)):
    s='steve'; bd=(br[0] if dir_ else 4,0,5); be=(br[1] if esq else 4,0,-16 if esq else -4)
    return [P('c',(0,0,0),(0,0,0),[B(s,(0,0),-4,-8,-4,8,8,8),B(s,(16,16),-4,0,-2,8,12,4)],[*(elmo() if elmo else []),*([colar()] if col else []),*([roda_costas(rod=='aberta')] if rod else []),*([cinto()] if nuc else []),
        P('bd',(-5,2,0),bd,[B(s,(40,16),-3,-2,-2,4,12,4)],(man() if man else [])+([dir_] if dir_ else [])),P('be',(5,2,0),be,[B(s,(32,48),-1,-2,-2,4,12,4)],[esq] if esq else [])]),
        P('pd',(-1.9,12,0),(passo,0,0),[B(s,(0,16),-2,0,-2,4,12,4)]+(botas3(-1) if bot else [])),P('pe',(1.9,12,0),(-passo,0,0),[B(s,(16,48),-2,0,-2,4,12,4)]+(botas3(1) if bot else []))]
lua=lambda:M.machadao(machadoes27.PARES['a'][0],-1,9,20,0,.72)
def chicote(): q=vox(ten_final(),(6,25),.62,40,False,-32); q['p']=(1,9,0); return q
# ---------------------------------------------------------------- pranchas
SLOT=lambda im,x,y,a:(G.casa(im,x,y,a,160),G.casa(im,x+186,y,a,96),G.casa(im,x+186,y+118,a,32))
def bg(im,x,y,w,h): ImageDraw.Draw(im).rectangle((x,y,x+w,y+h),fill=(52,58,68))
def pr_manoplas():
    m=14; cw=470; H_=1010; im=Image.new('RGB',(4*(cw+m)+m,H_),G.ESC); d=ImageDraw.Draw(im); G.texto(d,(m,10),'Manopla Podre: 3 versões novas, com a A ao lado',30)
    for i,(n,(fr,ic,f)) in enumerate([('A (anterior)',('lembra luva de forno',bra_a,lambda:[bra_a3()]))]+[(k.upper(),v) for k,v in MAN.items()]):
        x=m+i*(cw+m); y=60; bg(im,x,y,cw,H_-y-m); d=ImageDraw.Draw(im); G.texto(d,(x+10,y+6),n,24,(255,170,120) if i==0 else (255,210,90)); G.texto(d,(x+10,y+38),fr,15,(225,225,225),False); SLOT(im,x+20,y+76,ic()[0])
        l=(220,250); s=f(); im.paste(solto(s,l,35),(x+10,y+260)); im.paste(solto(s,l,215),(x+240,y+260)); a=pessoa(man=f); b=pessoa(man=f,dir_=lua()); im.paste(solto(a,(220,390),30),(x+10,y+522)); im.paste(solto(b,(220,390),30),(x+240,y+522))
    im.save(f'{AQUI}/manoplas.png')
def pr_equip(man,elm):
    m=14; W=1960; im=Image.new('RGB',(W,2010),G.ESC); d=ImageDraw.Draw(im); G.texto(d,(m,10),'Equipamento do Nether: tudo vestido ao mesmo tempo',30); t=dict(elmo=ELMO[elm][1],man=MAN[man][2],col=True,nuc=True,bot=True,dir_=lua(),esq=chicote()); L=(376,560)
    ps=[('De frente',pessoa(rod='fechada',**t),0),('Três quartos',pessoa(rod='fechada',**t),35),('Costas, roda fechada',pessoa(rod='fechada',**t),205),('Costas, roda aberta',pessoa(rod='aberta',**t),205),('De frente, roda aberta',pessoa(rod='aberta',**t),25)]; e=min(cabe(p,L,(y,),m=14) for _,p,y in ps)
    for i,(n,p,y) in enumerate(ps): x=m+i*(L[0]+m); G.texto(ImageDraw.Draw(im),(x,56),n,18,(255,210,90)); im.paste(foto(p,y,e,L),(x,84))
    y=666; G.texto(ImageDraw.Draw(im),(m,y),'Elmo de Presas: 3 opções',26,(120,230,140)); cw=634
    for i,(k,(fr,f)) in enumerate(ELMO.items()):
        x=m+i*(cw+m); Y=y+40; bg(im,x,Y,cw,520); d=ImageDraw.Draw(im); G.texto(d,(x+10,Y+6),k.upper(),24,(255,210,90)); G.texto(d,(x+42,Y+12),fr,16,(225,225,225),False); SLOT(im,x+20,Y+52,ic_elmo(k)[0]); l=(300,236); im.paste(solto(f(),l,35),(x+324,Y+44))
        cab=[P('c',(0,0,0),(0,0,0),[B('steve',(0,0),-4,-8,-4,8,8,8)],f())]
        for j,(yw) in enumerate((0,35,205)): im.paste(solto(cab,(198,218),yw),(x+10+j*207,Y+292))
    y=1240; G.texto(ImageDraw.Draw(im),(m,y),'Cada peça separada',26,(120,230,140)); cw=375
    itens=[('Manopla Podre '+man.upper(),MAN[man][1],MAN[man][2](),dict(man=MAN[man][2]),30),('Osso Furioso, colar',ic_colar,[colar()],dict(col=True),20),('Roda de Fogo, costas',lambda:roda(),[roda_costas()],dict(rod='fechada'),205),('Núcleo de Magma, cinto',lambda:nucleo(0),[cinto()],dict(nuc=True),25),('Botas de Strider',botas,[P('a',(-1.9,0,0),(0,0,0),botas3(-1)),P('b',(1.9,0,0),(0,0,0),botas3(1))],dict(bot=True),30)]
    for i,(n,ic,s,k,yw) in enumerate(itens):
        x=m+i*(cw+m); Y=y+40; bg(im,x,Y,cw,700); G.texto(ImageDraw.Draw(im),(x+10,Y+8),n,18,(255,210,90)); SLOT(im,x+20,Y+48,ic()[0]); im.paste(solto(s,(355,200),yw),(x+10,Y+226)); p=pessoa(**k); im.paste(solto(p,(355,254),yw),(x+10,Y+436))
    im.save(f'{AQUI}/equipamento-nether.png')
def caixas_mundo(ps,Rm=np.eye(3),o=np.zeros(3),cam='',e=1.):
    for p in ps:
        n=cam+'/'+p['n']; o2=o+e*Rm@np.array(p['p'],float); R2=Rm@(p['r'] if isinstance(p['r'],np.ndarray) else rot(p['r'])); e2=e*p.get('s',1)
        for k in p['c']: yield n,o2,R2*e2,np.array(k['p'],float),np.array(k['t'],float)
        yield from caixas_mundo(p['f'],R2,o2,n,e2)
def cruza(ps,fa,fb,passo=.25):      # volume em comum, em pixels cúbicos, entre dois grupos de peças
    cs=list(caixas_mundo(ps)); A=[c for c in cs if fa(c[0])]; B_=[c for c in cs if fb(c[0])]; pts=[]
    for n,o,R,p,t in A:
        g=[np.arange(passo/2,q,passo) if q>passo else np.array([q/2]) for q in t]; q=np.stack(np.meshgrid(*g,indexing='ij'),-1).reshape(-1,3)+p; pts.append(o+q@R.T)
    q=np.concatenate(pts); m=np.zeros(len(q),bool)
    for n,o,R,p,t in B_: l=(q-o)@np.linalg.inv(R).T; m|=((l>p+.02)&(l<p+t-.02)).all(1)
    return len(np.unique(np.floor(q[m]/passo),axis=0))*passo**3
def medidas(man,elm):
    t=dict(elmo=ELMO[elm][1],man=MAN[man][2],col=True,nuc=True,bot=True,dir_=lua(),esq=chicote()); tem=lambda *a:(lambda n:any(k in n for k in a)); base=lambda n:n in('/c','/pd','/pe')
    for rd in('fechada','aberta'):
        p=pessoa(rod=rd,**t); print(rd,'roda x elmo',cruza(p,tem('/roda'),tem('/elmo')),'roda x braços/armas',cruza(p,tem('/roda'),tem('/bd','/be')),'roda x corpo',cruza(p,tem('/roda'),base))
    corpo=lambda n:n=='/c'; mao=lambda n:'/bd/mao' in n; print('colar x cinto',cruza(p,tem('/colar'),tem('/cinto')),'colar x corpo',cruza(p,tem('/colar'),corpo),'mão direita x corpo e pernas',cruza(p,mao,base),'chicote x corpo',cruza(p,tem('/be/mao'),base),'elmo x mãos',cruza(p,tem('/elmo'),tem('/bd','/be')))
    q=pessoa(**{**t,'dir_':None}); print('manopla parada x corpo e pernas',cruza(q,mao,base)); a=pessoa(bot=True,passo=0); print('bota x bota',cruza([dict(a[1],n='D'),dict(a[2],n='E')],tem('/D'),tem('/E')))
    for k,(_,f) in ELMO.items():
        r=[]
        for y,pt in((0,0),(35,10),(-35,10),(0,25)):
            face=[P('f',(0,0,0),(0,0,0),[K(liso('#ff00ff'),8,5,.02,0,-5,-4.02,luz=True)])]; cab=[P('c',(0,0,0),(0,0,0),[B('steve',(0,0),-4,-8,-4,8,8,8)])]; c=lambda z:(lambda a:((a[...,0]>200)&(a[...,1]<40)&(a[...,2]>200)).sum())(np.array(foto(z,y,12,(300,300),pitch=pt,centro=(0,-4),ss=1)).astype(int)); r.append(round(100-100*c(face+cab+f())/c(face+cab)))
        print('elmo',k,'tapa % do rosto (frente, 35, -35, de cima):',r)
if __name__=='__main__':
    if 'medidas' in __import__('sys').argv: medidas('c','a')
    import sys
    if 'm' in sys.argv: pr_manoplas()
    if 'e' in sys.argv: pr_equip(sys.argv[2],sys.argv[3])
