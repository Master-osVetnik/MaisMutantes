"""Formas das criaturas, em pixels do modelo do Minecraft: y cresce para baixo, chão em y=24, frente em z negativo.
P(nome, pivô, rotação em graus, caixas, filhos). O começo do nome diz como a peça se mexe (Java: ModeloMutante).
C(x,y,z,largura,altura,profundidade, material, enfeites). Enfeite: (face, x, y, l, a, cor[, 'brilho'])."""
def C(x,y,z,w,h,d,mat,*enf): return dict(p=(x,y,z),t=(w,h,d),m=mat,e=list(enf))
def P(nome,pivo,rot=(0,0,0),caixas=(),filhos=()): return dict(n=nome,p=pivo,r=rot,c=list(caixas),f=list(filhos))
def espelha(p):
    """Mesma peça do outro lado: esquerda (_e, x positivo) vira direita (_d)."""
    q=dict(n=p['n'].replace('_e','_d'),p=(-p['p'][0],)+tuple(p['p'][1:]),r=(p['r'][0],-p['r'][1],-p['r'][2]),c=[],f=[espelha(x) for x in p['f']])
    for c in p['c']:
        (x,y,z),(w,h,d)=c['p'],c['t']
        troca={'esq':'dir','dir':'esq'}; en=[]
        for e in c['e']:
            f,ex,ey,ew,eh=e[:5]; ww={'esq':d,'dir':d}.get(f,w)
            en.append((troca.get(f,f),ww-ex-ew,ey,ew,eh)+tuple(e[5:]))
        q['c'].append(dict(p=(-x-w,y,z),t=(w,h,d),m=c['m'],e=en))
    return q
def par(p): return [p,espelha(p)]
def patas(pares):
    """pares: (x,y,z,caixas). Alterna o passo em diagonal."""
    r=[]
    for i,(x,y,z,cs) in enumerate(pares):
        a,b=par(P('perna_e%d'%i,(x,y,z),(0,0,0),cs))
        a['n']='perna_%s_e%d'%('ab'[i%2],i); b['n']='perna_%s_d%d'%('ba'[i%2],i); r+=[a,b]
    return r
import math
V='#ff2a1a'
M={}
# ---------------------------------------------------------------- vaca
def olho(face,x,y,cor=V,l=2,a=2): return (face,x,y,l,a,cor,'brilho')
chifre=P('chifre_e',(6,-4,-5),(0,0,0),[C(0,-2,-2,6,5,5,'osso'),C(4,-9,-2,4,8,4,'osso'),C(3,-14,-1,3,5,3,'osso')])
M['vaca']=dict(tam=(128,128),p=[
 P('corpo',(0,2,0),(0,0,0),[C(-10,-11,-14,20,21,16,'vaca'),C(-8,-7,2,16,16,14,'vaca'),C(-7,-15,-11,14,4,11,'vaca'),C(-5,9,6,10,4,8,'rosa'),
   C(-4,13,8,2,3,2,'rosa'),C(2,13,8,2,3,2,'rosa'),C(-1,13,11,2,3,2,'rosa')],[
   P('cabeca',(0,-5,-13),(8,0,0),[C(-6,-6,-10,12,11,10,'vaca',olho('frente',1,3),olho('frente',9,3),('frente',4,0,4,8,'#e9e2d6')),
      C(-5,1,-14,10,6,5,'focinho',('frente',1,1,2,2,'#3c2a27'),('frente',7,1,2,2,'#3c2a27'))],
      par(chifre)+[P('mandibula',(0,7,-10),(0,0,0),[C(-4,0,-3,8,2,7,'focinho')])]),
   P('cauda',(0,-5,16),(20,0,0),[C(-1,0,0,2,12,2,'vaca'),C(-2,12,-1,4,5,4,'pelo_escuro')])])]
 +patas([(7,9,-8,[C(-4,-3,-4,8,10,8,'vaca'),C(-3,7,-3,6,5,6,'vaca'),C(-3.5,12,-4,7,3,7,'casco')]),(5,10,11,[C(-3.5,-3,-3.5,7,12,7,'vaca'),C(-3,9,-3.5,6,5,6,'casco')])]))
# ---------------------------------------------------------------- galinha de três cabeças
def cab_galinha(n,x,rz,rx,alt):
    return P('pescoco%s'%n,(x,-7,-6),(rx,0,rz),[C(-2,-alt,-2,4,alt+2,4,'pena')],[
      P('cabeca%s'%n,(0,-alt,0),(-rx,0,-rz),[C(-3.5,-7,-5,7,8,7,'pena',olho('esq',2,2),olho('dir',3,2)),C(-1,-11,-4,2,4,6,'crista'),C(-1.5,1,-6,3,4,2,'crista')],
        [P('bico%s'%n,(0,-3,-5),(0,0,0),[C(-2.5,-1,-5,5,2,5,'bico')]),P('mandibula%s'%n,(0,-1,-5),(8,0,0),[C(-2,0,-4,4,1,4,'bico')])])])
def asa_g(n,y,z,l): return P('asa_e%s'%n,(8,y,z),(0,0,-12),[C(0,0,-4,2,9,13,'pena'),C(0.5,9,-2,1,4,12,'pena_escura')])
M['galinha']=dict(tam=(128,128),p=[
 P('corpo',(0,3,0),(-6,0,0),[C(-8,-10,-9,16,15,18,'pena'),C(-6,5,-6,12,3,12,'pena'),C(-5,-9,9,10,9,4,'pena')],
   [cab_galinha('1',0,0,14,13),cab_galinha('2',5,24,20,9),cab_galinha('3',-5,-24,20,9)]+par(asa_g('',-9,-3,14))
   +[P('cauda%d'%i,(x,-7,11),(38,ry,0),[C(-2,-1,0,4,1,13,'pena_escura')]) for i,(x,ry) in enumerate([(-3,-22),(0,0),(3,22)])])]
 +patas([(4.5,9,0,[C(-3,-3,-3,6,8,6,'pena'),C(-1.5,5,-1.5,3,9,3,'bico'),C(-4,13,-7,2,2,8,'bico'),C(-1,13,-8,2,2,9,'bico'),C(2,13,-7,2,2,8,'bico'),C(-1,12,1,2,3,4,'bico')])]))
# ---------------------------------------------------------------- porco
presa=P('presa_e',(4,3,-9),(0,0,0),[C(0,0,-2,4,2,2,'osso'),C(3,-5,-3,2,6,2,'osso')])
presa2=P('presa2_e',(6,5,-6),(0,-8,0),[C(0,-1,-2,5,3,3,'osso'),C(4,-7,-4,2,7,3,'osso')])
M['porco']=dict(tam=(128,128),p=[
 P('corpo',(0,5,0),(0,0,0),[C(-10,-12,-13,20,19,15,'porco'),C(-8,-9,2,16,15,12,'porco')],
  [P('cabeca',(0,-3,-12),(6,0,0),[C(-8,-8,-9,16,14,10,'porco',olho('frente',2,4,'#ffd21a'),olho('frente',12,4,'#ffd21a'),('frente',2,3,4,1,'#8f4a4a'),('frente',10,3,4,1,'#8f4a4a')),
     C(-5,-2,-13,10,7,4,'focinho_porco',('frente',1,2,2,3,'#7a3434'),('frente',7,2,2,3,'#7a3434'))],
     par(presa)+par(presa2)+par(P('orelha_e',(6,-7,-3),(0,-15,35),[C(-1,-6,-1,5,7,2,'porco')]))+[P('mandibula',(0,5,-8),(0,0,0),[C(-5,0,-3,10,2,9,'focinho_porco')])]),
   P('crina',(0,-12,0),(0,0,0),[C(-1.5,-5+abs(i-1),-12+i*6,3,6-abs(i-1),4,'espinho') for i in range(4)]+[C(4,-3,-9,2,4,3,'espinho'),C(-6,-3,-9,2,4,3,'espinho'),C(5,-3,-2,2,4,3,'espinho'),C(-7,-3,-2,2,4,3,'espinho')]),
   P('cauda',(0,-5,14),(-25,0,0),[C(-1,-1,0,2,2,5,'porco'),C(1,-4,3,2,5,2,'porco'),C(-1,-5,3,3,2,2,'porco')])])]
 +patas([(6.5,11,-8,[C(-3.5,-2,-3.5,7,11,7,'porco'),C(-4,9,-4.5,8,4,8,'casco')]),(5,11,9,[C(-3,-2,-3,6,11,6,'porco'),C(-3.5,9,-4,7,4,7,'casco')])]))
# ---------------------------------------------------------------- ovelha
carneiro=P('chifre_e',(5,-5,-2),(0,0,0),[C(0,-2,-3,5,6,7,'chifre'),C(2,3,-6,5,6,6,'chifre'),C(3,6,-11,4,4,6,'chifre'),C(4,2,-13,3,6,3,'chifre')])
M['ovelha']=dict(tam=(128,128),p=[
 P('corpo',(0,-1,1),(0,0,0),[C(-13,-12,-11,26,23,24,'la'),C(-9,-17,-7,18,5,17,'la')],[
   P('tufo_e',(12,-3,-1),(0,0,0),[C(0,-6,-7,4,13,15,'la')]),P('tufo_d',(-12,-3,-1),(0,0,0),[C(-4,-6,-7,4,13,15,'la')]),
   P('cabeca',(0,-2,-11),(6,0,0),[C(-5,-6,-10,10,12,10,'pele_ovelha',olho('frente',1,4,'#4fd8ff'),olho('frente',7,4,'#4fd8ff'),('frente',3,9,4,2,'#6d5548')),C(-6,-9,-7,12,5,8,'la')],
      par(carneiro)+[P('mandibula',(0,5,-9),(0,0,0),[C(-3,0,-1,6,2,7,'pele_ovelha')])]),
   P('cauda',(0,2,13),(15,0,0),[C(-3,-3,0,6,7,4,'la')])])]
 +patas([(7,10,-6,[C(-3.5,-2,-3.5,7,8,7,'la'),C(-2.5,6,-2.5,5,8,5,'pele_ovelha')]),(7,10,9,[C(-3.5,-2,-3.5,7,8,7,'la'),C(-2.5,6,-2.5,5,8,5,'pele_ovelha')])]))
# ---------------------------------------------------------------- allay
def braco_al(n,y,l,rz,rx=0): return P('braco_e%s'%n,(5,y,0),(rx,0,rz),[C(0,-1,-2,4,l,4,'allay'),C(-0.5,l-1,-2.5,5,5,5,'allay_claro'),C(0,l+4,-2,1,3,1,'allay_claro'),C(2,l+4,-2,1,3,1,'allay_claro')])
def desfaz(rx,rz):
    """Rotação que anula Rz(rz)·Rx(rx), na ordem do Minecraft (Rz·Ry·Rx), para a cabeça ficar em pé na ponta do pescoço."""
    a,c=math.radians(-rx),math.radians(-rz); ca,sa,cc,sc=math.cos(a),math.sin(a),math.cos(c),math.sin(c)
    m=[[cc,-sc,0],[ca*sc,ca*cc,-sa],[sa*sc,sa*cc,ca]]        # Rx(a)·Rz(c)
    return tuple(round(math.degrees(v),3) for v in (math.atan2(m[2][1],m[2][2]),-math.asin(m[2][0]),math.atan2(m[1][0],m[0][0])))
def cab_allay(n,base,alvo):
    """Pescoço fino de base até alvo (centro de baixo da cabeça), com a cabeça sempre em pé."""
    dx,dy,dz=[alvo[i]-base[i] for i in range(3)]; l=math.sqrt(dx*dx+dy*dy+dz*dz)
    rx,rz=round(math.degrees(math.asin(-dz/l)),2),round(math.degrees(math.atan2(dx,-dy)),2); q=int(round(l))
    return P('pescoco%d'%n,base,(rx,0,rz),[C(-1.5,-q-1,-1.5,3,q+2,3,'allay')],[P('apoio%d'%n,(0,-l,0),desfaz(rx,rz),[],[
      P('cabeca%d'%n,(0,0,0),(0,0,0),[C(-4.5,-8,-4.5,9,8,9,'allay',olho('frente',1,3,'#f4ffff',2,3),olho('frente',6,3,'#f4ffff',2,3)),
        C(-5,-10.5,-1,2,4,2,'allay_claro'),C(3,-10.5,-1,2,4,2,'allay_claro'),C(-1,-12,-1,2,5,2,'allay_claro')],
        [P('boca%d'%n,(0,-1.2,-4.6),(0,0,0),[C(-1.5,-1,-0.1,3,2,1,'boca_allay')])])])])
def perna_al(i,x,z,rx,rz):
    return P('perna_%s_e%d'%('ab'[i],i),(x,7,z),(rx,0,rz),[C(-2,-1,-2,4,8,4,'allay_roupa')],
      [P('joelho_e%d'%i,(0,6.5,0),(16,0,0),[C(-1.5,0,-1.5,3,6,3,'allay'),C(-2,5,-3,4,3,5,'allay_claro')])])
M['allay']=dict(tam=(128,128),p=[
 P('corpo',(0,2,0),(6,0,0),[C(-6,-8,-3.5,12,9,7,'allay',('frente',5,2,2,4,'#d9ffff','brilho'),('frente',4,3,4,2,'#d9ffff','brilho')),C(-5.5,1,-4.5,11,7,9,'allay_roupa')],
   # duas cabeças altas e duas baixas, cada uma numa profundidade: de lado nenhuma tapa a outra
   [cab_allay(1,(-2,-7,-1),(-5.5,-16.5,-5)),cab_allay(2,(2,-7,1),(5.5,-17.5,5)),cab_allay(3,(-4,-6,-1),(-15.5,-8.5,-7)),cab_allay(4,(4,-6,1),(15.5,-9.5,4))]
   +par(braco_al('',-3,12,-58))+par(braco_al('2',1,9,-22,-55))
   +par(perna_al(0,3,-2.5,-24,-8))+par(perna_al(1,4,2.5,14,-30))
   +par(P('asa_e',(2,-1,4),(0,-22,-3),[C(0,-7,0,26,12,1,'asa_allay')]))+par(P('asa_e2',(2,4,4),(0,-18,30),[C(0,-3,0,19,10,1,'asa_allay')])))])
# ---------------------------------------------------------------- coelho
def orelha_c(x,rz,l): return P('orelha_%s%d'%('e' if x>0 else 'd',l),(x,-6,0),(-12,0,rz),[C(-2,-l,-1,4,l,2,'coelho',('frente',1,1,2,l-3,'#c98a80'))])
M['coelho']=dict(tam=(128,128),p=[
 P('corpo',(0,8,3),(0,0,0),[C(-8,-6,-6,16,16,14,'coelho')],[
   P('peito',(0,-5,-1),(18,0,0),[C(-8,-12,-6,16,14,12,'coelho'),C(-5,-10,-8,10,11,3,'coelho_claro')],[
     P('cabeca',(0,-11,-3),(-18,0,0),[C(-6,-9,-9,12,11,12,'coelho',olho('frente',1,3),olho('frente',9,3),('frente',5,6,2,1,'#c98a80')),C(-3.5,-3,-11,7,5,3,'coelho_claro',('frente',2,0,3,1,'#5a2f2a'))],
        [orelha_c(3,9,17),orelha_c(-3,-9,16),orelha_c(5,38,11),orelha_c(-5,-38,10),P('mandibula',(0,2,-9),(6,0,0),[C(-2,0,-1,2,4,1,'dente'),C(0.2,0,-1,2,4,1,'dente'),C(-3,0,0,6,2,7,'coelho_claro')])]),
     ]+par(P('braco_e',(8,-8,-2),(-38,0,-8),[C(0,-2,-3,5,12,6,'coelho'),C(0.5,10,-2.5,4,5,5,'coelho_claro'),C(0.5,15,-2,1,3,1,'dente'),C(2,15,-2,1,3,1,'dente'),C(3.5,15,-2,1,3,1,'dente')]))),
   P('cauda',(0,5,8),(0,0,0),[C(-3.5,-3,0,7,7,5,'coelho_claro')])])]
 +par(P('salto_e',(8,14,5),(0,0,0),[C(-2,-6,-6,6,12,12,'coelho'),C(-2,6,-13,6,4,17,'coelho'),C(-1.5,8,-15,1,2,2,'dente'),C(0.5,8,-15,1,2,2,'dente'),C(2.5,8,-15,1,2,2,'dente')])))
# ---------------------------------------------------------------- abelha
M['abelha']=dict(tam=(128,128),p=[
 P('corpo',(0,6,0),(0,0,0),[C(-9,-9,-10,18,17,14,'abelha')],[
   P('cabeca',(0,-1,-10),(4,0,0),[C(-7,-7,-7,14,13,7,'abelha_cara',olho('frente',0,2,'#ff3a1a',4,5),olho('frente',10,2,'#ff3a1a',4,5),olho('frente',5,1,'#ff3a1a',1,1),olho('frente',8,1,'#ff3a1a',1,1))],
      par(P('antena_e',(3,-7,-6),(25,0,14),[C(-0.5,-8,-0.5,1,8,1,'preto'),C(-1,-10,-1,2,2,2,'abelha_cara')]))+par(P('pinca_e',(3,5,-7),(0,14,0),[C(-1,-1,-5,3,3,6,'preto'),C(-3,-0.5,-6,3,2,2,'preto')]))),
   P('abdome',(0,-1,4),(-16,0,0),[C(-8,-7,0,16,15,11,'abelha_listra'),C(-5.5,-4,11,11,10,5,'abelha_listra')],[
      P('ferrao',(0,1,16),(0,0,0),[C(-1.5,-1.5,0,3,3,5,'preto'),C(-0.5,-0.5,5,1,1,6,'osso'),C(-4.5,1,-1,2,2,8,'preto'),C(2.5,1,-1,2,2,8,'preto')])]),
   ]+par(P('asa_e',(4,-9,-3),(0,-14,-24),[C(0,0,-5,22,1,12,'asa_abelha')]))+par(P('asa_e2',(4,-9,2),(0,-34,-12),[C(0,0,-3,16,1,9,'asa_abelha')]))
   +[P('tent%d%s'%(i,l),(sx*6,8,-7+i*5),(18,0,-sx*14),[C(-1.5,-1,-1.5,3,6,3,'preto'),C(-1,5,-1,2,6,2,'preto')]) for i in range(3) for l,sx in(('e',1),('d',-1))])])
# ---------------------------------------------------------------- cabra
ch1=P('chifre_e',(2.5,-8,-2),(-28,0,14),[C(-1.5,-9,-1.5,4,10,4,'chifre'),C(-1,-17,0,3,9,3,'chifre'),C(-0.5,-22,2,2,6,2,'chifre')])
ch2=P('chifre2_e',(4.5,-5,0),(0,0,0),[C(0,-1.5,-1.5,7,4,4,'chifre'),C(5,1,-5,3,3,6,'chifre'),C(5,-1,-10,2,3,5,'chifre')])
M['cabra']=dict(tam=(128,128),p=[
 P('corpo',(0,1,0),(0,0,0),[C(-8,-12,-12,16,20,14,'cabra'),C(-7,-8,2,14,15,12,'cabra'),C(-8.5,6,-10,17,6,11,'cabra_franja'),C(-6,-15,-9,12,4,9,'cabra')],[
   P('pescoco',(0,-7,-10),(34,0,0),[C(-5,-12,-4,10,15,9,'cabra')],[
     P('cabeca',(0,-11,0),(-28,0,0),[C(-5,-8,-6,10,10,9,'cabra',olho('esq',1,3,'#ffb01a'),olho('dir',6,3,'#ffb01a')),C(-3.5,-4,-12,7,7,7,'cabra',('frente',1,1,1,2,'#51413a'),('frente',5,1,1,2,'#51413a')),C(-2,3,-10,4,8,3,'cabra_franja')],
       par(ch1)+par(ch2)+[P('mandibula',(0,3,-7),(0,0,0),[C(-3,0,-4,6,1,7,'cabra')])])]),
   P('cauda',(0,-6,13),(35,0,0),[C(-2,-1,0,4,3,6,'cabra')])])]
 +patas([(5.5,7,-7,[C(-3,-2,-3,6,11,6,'cabra'),C(-2.5,9,-2.5,5,5,5,'cabra_perna'),C(-3,14,-3.5,6,3,6,'casco')]),(5,7,10,[C(-3,-2,-3,6,11,6,'cabra'),C(-2.5,9,-2.5,5,5,5,'cabra_perna'),C(-3,14,-3.5,6,3,6,'casco')])]))
# ---------------------------------------------------------------- lula
import math
def tent(i,n,r,l):
    a=2*math.pi*(i+.5)/n; g=math.degrees(a)
    return P('tent%d'%i,(round(math.sin(a)*r,2),3,round(-math.cos(a)*r,2)),(-24,-g,0),[C(-2,0,-2,4,l,4,'lula',*[('tras',1,k,1,1,'#e7b9b0') for k in range(1,l,3)])],
      [P('ponta%d'%i,(0,l,0),(20,0,0),[C(-1.5,0,-1.5,3,l-1,3,'lula',*[('tras',1,k,1,1,'#e7b9b0') for k in range(1,l-1,3)])],
        [P('ponta%db'%i,(0,l-1,0),(22,0,0),[C(-1,0,-1,2,l-3,2,'lula')])])])
M['lula']=dict(tam=(128,128),p=[
 P('corpo',(0,-6,0),(0,0,0),[C(-10,-18,-10,20,22,20,'lula',olho('frente',2,12,'#ffe14a',4,5),olho('frente',14,12,'#ffe14a',4,5),('frente',3,13,2,3,'#1a0a16'),('frente',15,13,2,3,'#1a0a16'),olho('esq',4,13,'#ffe14a',3,3),olho('dir',13,13,'#ffe14a',3,3)),C(-7,-25,-7,14,7,14,'lula'),C(-4,-30,-4,8,5,8,'lula'),C(-3,2,-3,6,5,6,'preto')],
   par(P('barbatana_e',(9,-16,0),(0,0,-28),[C(0,-3,-6,9,2,12,'lula')]))+[tent(i,10,7.5,11) for i in range(10)])])
# ---------------------------------------------------------------- tartaruga
def nad(x,z,ry,w): return P('x',(x,15,z),(0,ry,22),[C(-1,-2,-4,w,4,9,'tartaruga'),C(w-2,-1,-5,3,3,3,'osso'),C(w-2,-1,0,3,3,3,'osso')])
def nads():
    r=[]
    for i,(x,z,ry,w) in enumerate([(11,-9,18,15),(11,12,-24,12)]):
        p=nad(x,z,ry,w); p['n']='nad_e%d'%i; r+=par(p)
    return r
esp=[C(x,y,z,4,h,4,'espinho_casco') for x,y,z,h in[(-2,-21,-8,6),(-2,-23,0,8),(-2,-21,8,6),(-10,-16,-6,7),(6,-16,-6,7),(-10,-16,5,7),(6,-16,5,7),(-15,-10,-2,5),(11,-10,-2,5)]]
M['tartaruga']=dict(tam=(256,128),p=[
 P('corpo',(0,12,0),(0,0,0),[C(-15,-6,-13,30,8,30,'casco_t'),C(-12,-12,-10,24,6,24,'casco_t'),C(-8,-16,-6,16,4,16,'casco_t'),C(-13,2,-12,26,4,28,'barriga_t')]+esp,[
   P('cabeca',(0,0,-13),(0,0,0),[C(-5,-6,-12,10,9,13,'tartaruga',olho('esq',2,2,'#ffe14a'),olho('dir',9,2,'#ffe14a'),('frente',1,5,8,1,'#1f3d1e')),C(-3,-3,-15,6,5,4,'osso'),C(-6,-8,-9,12,3,6,'tartaruga')],
      [P('mandibula',(0,3,-3),(6,0,0),[C(-4,0,-10,8,2,11,'barriga_t')])]),
   P('cauda',(0,2,16),(-10,0,0),[C(-2.5,-2,0,5,4,8,'tartaruga'),C(-1.5,-1,8,3,3,6,'espinho_casco')])])]+nads())
# ---------------------------------------------------------------- aldeão
def br(n,y,l,rx,rz): return P('braco_e%s'%n,(8,y,0),(rx,0,rz),[C(0,-3,-3.5,7,l,7,'manto'),C(1,l-3,-2.5,5,5,5,'pele'),C(0.5,l+1,-3,6,4,6,'pele')])
M['aldeao']=dict(tam=(128,128),p=[
 P('corpo',(0,2,0),(8,0,0),[C(-9,-13,-6,18,17,12,'manto',('frente',6,1,6,14,'#4a2f22'),('frente',8,3,2,2,'#2fd860','brilho')),C(-8,4,-5,16,8,10,'manto')],[
   P('cabeca',(0,-12,-3),(-8,0,0),[C(-7,-18,-7,14,18,13,'pele',olho('frente',2,9,'#37ff6a',3,2),olho('frente',9,9,'#37ff6a',3,2),('frente',1,7,12,2,'#3b2419'),('dir',3,2,1,6,'#8a4a3c'),('dir',4,7,1,4,'#8a4a3c'),('esq',6,1,1,5,'#8a4a3c'),('esq',7,5,1,4,'#8a4a3c')),C(-2.5,-8,-11,5,9,4,'nariz'),C(-5,-22,-5,10,4,9,'pele')],
     [P('mandibula',(0,-1,-2),(0,0,0),[C(-5,0,-5,10,3,8,'pele',('frente',2,0,6,1,'#f1ead8'))])]),
   ]+par(br('',-9,16,-10,-38))+par(br('2',0,11,-58,6)))]
 +patas([(4.5,13,0,[C(-4,-2,-4,8,9,8,'manto'),C(-4,7,-5,8,4,9,'bota')])]))
# ---------------------------------------------------------------- aranha
def pa(i,l,s):
    ry=[48,24,2,-20,-44][i]
    return P('pata_%s_%s%d'%('ab'[(i+(s<0))%2],l,i),(s*7,1,-6+i*3),(0,s*ry,0),[],[P('coxa_%s%d'%(l,i),(0,0,0),(0,0,-s*38),[C(0 if s>0 else -15,-2,-2,15,4,4,'aranha')],
      [P('canela_%s%d'%(l,i),(s*14,0,0),(0,0,s*96),[C(0 if s>0 else -23,-1.5,-1.5,23,3,3,'aranha')])])])
M['aranha']=dict(tam=(128,128),p=[
 P('corpo',(0,10,0),(0,0,0),[C(-8,-6,-9,16,12,15,'aranha')],[
   P('abdome',(0,-3,5),(14,0,0),[C(-12,-12,0,24,19,22,'aranha',('cima',10,4,4,3,'#c01818'),('cima',11,7,2,3,'#c01818'),('cima',10,10,4,4,'#c01818')),C(-8,-15,4,16,4,14,'aranha'),C(-2,-19,5,3,5,3,'espinho'),C(3,-18,11,3,4,3,'espinho'),C(-6,-18,13,3,4,3,'espinho'),C(-3,0,22,6,5,4,'espinho')]),
   P('cabeca',(0,0,-9),(0,0,0),[C(-7,-7,-10,14,12,10,'aranha',*[olho('frente',x,y,V,l,a) for x,y,l,a in[(1,4,3,3),(10,4,3,3),(5,5,1,2),(8,5,1,2),(2,1,2,2),(10,1,2,2),(5,2,1,1),(8,2,1,1)]])],
     par(P('quelicera_e',(3.5,4,-9),(10,0,-6),[C(-2,0,-2,4,6,4,'aranha'),C(-1,6,-1.5,2,5,2,'osso',('frente',0,3,2,2,'#7ee03a','brilho'))])))
   ]+[pa(i,l,s) for i in range(5) for l,s in(('e',1),('d',-1))])])
# ---------------------------------------------------------------- raposa de cinco caudas
def cr(i,rx,ry): return P('cauda%d'%i,(ry/14,-3,10),(rx,ry,0),[C(-2.5,-2.5,0,5,5,11,'raposa'),C(-3.5,-3.5,9,7,7,10,'raposa'),C(-2.5,-2.5,19,5,5,6,'raposa_branca')])
M['raposa']=dict(tam=(128,128),p=[
 P('corpo',(0,7,0),(0,0,0),[C(-6,-7,-11,12,12,22,'raposa'),C(-7,-9,-12,14,13,10,'raposa'),C(-5,2,-13,10,5,9,'raposa_branca')],[
   P('cabeca',(0,-5,-12),(4,0,0),[C(-7,-7,-9,14,11,10,'raposa',olho('frente',1,4,'#5affd0',3,2),olho('frente',10,4,'#5affd0',3,2),('frente',0,8,4,3,'#efe9e0'),('frente',10,8,4,3,'#efe9e0'),('frente',6,1,2,3,'#5affd0','brilho')),C(-3,-1,-15,6,4,6,'raposa_branca',('frente',2,0,2,1,'#231815'),('cima',1,0,4,6,'#d9772b'))],
      par(P('orelha_e',(4.5,-7,-3),(0,0,12),[C(-2.5,-7,-1,5,7,2,'raposa_preta'),C(-1.5,-10,-1,3,3,2,'raposa_preta')]))+[P('mandibula',(0,3,-8),(6,0,0),[C(-2.5,0,-6,5,1,8,'raposa_branca')])]),
   cr(0,14,0),cr(1,24,26),cr(2,24,-26),cr(3,48,13),cr(4,48,-13)])]
 +patas([(4.5,10,-8,[C(-2.5,-2,-2.5,5,9,5,'raposa'),C(-2,7,-2,4,5,4,'raposa_preta'),C(-2.5,12,-4,5,2,6,'raposa_preta')]),(4.5,10,8,[C(-2.5,-3,-3,5,10,6,'raposa'),C(-2,7,-1,4,5,4,'raposa_preta'),C(-2.5,12,-3,5,2,6,'raposa_preta')])]))
# ---------------------------------------------------------------- cavalo de oito patas
M['cavalo']=dict(tam=(128,128),p=[
 P('corpo',(0,-2,0),(0,0,0),[C(-8,-8,-15,16,16,15,'cavalo'),C(-7,-7,0,14,14,15,'cavalo')],[
   P('pescoco',(0,-3,-12),(32,0,0),[C(-4,-20,-5,8,22,11,'cavalo'),C(-1,-24,5,2,24,5,'crina_fogo')],[
     P('cabeca',(0,-18,-1),(-14,0,0),[C(-4.5,-7,-6,9,10,10,'cavalo',olho('esq',2,3,'#8a5bff'),olho('dir',6,3,'#8a5bff')),C(-3.5,-5,-15,7,7,9,'cavalo',('frente',1,2,1,2,'#8a5bff','brilho'),('frente',5,2,1,2,'#8a5bff','brilho')),C(-1,-10,2,2,6,4,'crina_fogo'),C(-1,-14,-5,2,8,2,'osso')],
        par(P('orelha_e',(3,-7,1),(0,0,10),[C(-1,-4,-1,2,5,2,'cavalo')]))+[P('mandibula',(0,2,-6),(5,0,0),[C(-3,0,-8,6,2,10,'cavalo')])])]),
   P('cauda',(0,-5,15),(28,0,0),[C(-2,0,-1,4,10,4,'crina_fogo'),C(-3,8,-2,6,12,6,'crina_fogo')])])]
 +patas([(x,5,z,[C(-3,-4,-3,6,12,6,'cavalo'),C(-2,8,-2,4,8,4,'cavalo_perna'),C(-2.5,16,-3,5,3,5,'casco_roxo')]) for x,z in[(6,-12),(8,-5),(7,4),(5,11)]]))
