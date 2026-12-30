#!/usr/bin/env python3
"""Golpes do Zumbi Meio Derretido: pedaços vivos, desabar e última chance. O bicho é o de zumbi_final.py, sem mudar textura nem peça.
Uso: source ambiente.sh; $PY golpes_zumbi.py. Refaz golpes-zumbi.png."""
from golpes_comum import *
import zumbi_final as ZF
from zumbi_derretendo import NJ,pronto2
CORES=dict(pele=NJ.VERDE,camisa=NJ.AZUL,calca=NJ.ROXO)
# ---- o bicho aprovado em outras poses (ângulos no mundo; -z é a frente)
def zumbi(queda=0,corpo=(4,0,6),cab=(3,0,5),bd=(-.03,.05,-1),be=((.22,1,-.30),(.03,1,-.12)),fios=(0,1,0),dedos=None,dz=0,k=None,perna=-4,sobe=0,poca=True):
    """queda: tombo do bicho todo em volta dos pés; fios: para onde pendem os pingos; k: escala do corpo; sobe: levanta (+) ou afunda (-)"""
    m,T,B=ZF.montado(); g=lambda n:acha(m['p'],n); Rg=gerar.rot((queda,0,0)); Rt=gerar.rot(corpo); Rc=gerar.rot(cab); f_=lambda d:(0,-1,0) if abs(uni(d)[1])<.9 else (0,0,-1)
    g('corpo')['r']=rel(Rg,Rt); g('cabeca')['r']=rel(Rt,Rc); g('braco_d')['r']=rel(Rt,eixo(bd,f_(bd))); R1,R2=(eixo(d,(0,0,-1) if abs(uni(d)[2])<.9 else (0,-1,0)) for d in be)
    g('braco_e')['r']=rel(Rt,R1); g('ante_e')['r']=rel(R1,R2); g('perna_d')['r']=(perna,4,2)
    for n,pai,d in(('q1',Rc,fios),('q2',Rc,fios),('fc1',Rt,fios),('fc2',Rt,fios),*((f'de{i}',R2,dedos or fios) for i in range(3))):
        q=g(n)
        if q: q['r']=rel(pai,eixo(d,(0,0,-1) if abs(uni(d)[2])<.9 else (0,-1,0)))
    if k: g('corpo')['k']=k
    preso=[p for p in m['p'] if p['n'].startswith('poca')]; solto=[p for p in m['p'] if p not in preso]
    for p in solto: p['p']=(p['p'][0],p['p'][1]-24-sobe,p['p'][2])
    m['p']=[P('zumbi',(0,0,dz),(0,0,0),[],[P('queda',(0,24,0),(queda,0,0),[],solto),*(preso if poca else [])])]; return m,T,B
def esparramado():
    """caído de bruços e achatado: o corpo tem metade da grossura e o rosto fica de pé, olhando para a frente"""
    z=zumbi(corpo=(90,0,0),cab=(0,-14,0),bd=(-.8,.0,-.65),be=((.75,0,-.65),(.25,0,-1)),fios=(.12,.0,-1),poca=False); g=lambda n:acha(z[0]['p'],n)
    c=g('corpo'); c['k']=(1.12,.95,.48); c['p']=(0,-2.6,8); g('cabeca')['p']=(0,-19,-1.2); g('braco_d')['p']=(-10,-15,1); g('braco_e')['p']=(10,-12,1)
    for n,x,y,yw in(('perna_d',-5,-2,-12),('melt_coxa',5.5,-2,14),('melt_canela',9,-1.6,26)):
        q=g(n); q['p']=(x,y,8 if n!='melt_canela' else 20); q['r']=euler(gerar.rot((0,yw,0))@gerar.rot((90,0,0))); q['k']=(1.1,.95,.55)
    return z
# ---- naco: 4 peças, 0,4 bloco de largura
def _naco(face,w,h,rng):
    a=DESENHO['pele_esc0'](face,w,h,rng); lz=gerar.LUZ[face]**.55
    if face in('esq','cima') and w>4:              # um retalho da camisa
        cs=CORES['camisa']; x,y=rng.randrange(max(1,w-1)),rng.randrange(max(1,h)); a[y:y+1,x:x+2,:3]=cs[len(cs)*2//3]*lz
    if face=='cima': a[h//2,w//2,:3]=np.minimum(255,CORES['pele'][-1]*1.25)       # brilho de molhado
    return a
DESENHO['naco']=_naco
FASE=dict(parado=((1,1,1),(1,1,1),0),esticado=((.92,.72,1.35),(.95,1.15,1),-1.6),encolhido=((1.12,1.15,.76),(1.15,.95,1.15),.3))
def naco(pos=(0,24,0),yaw=0,fase='parado',r=(0,0,0),rastro=False):
    """parado, esticado (a frente avança) e encolhido (o resto alcança): alternando os dois, ele rasteja como lesma"""
    kb,kl,dz=FASE[fase]; lo=P('naco_lomba',(0,-3,dz-.4),(0,0,0),[C(-2,-2,-2,4,2,4,'naco')]); lo['k']=kl
    ba=P('naco_base',(0,0,0),r,[C(-3,-3,-3,6,3,6,'naco')],[lo,P('naco_frente',(0,0,-3),(0,0,0),[C(-2,-2,-1,4,2,1,'naco')]),P('naco_rabo',(0,0,3),(0,0,0),[C(-1.5,-1,0,3,1,3,'naco')])]); ba['k']=kb
    ps=[ba]+([P('naco_rastro',(0,-.1,9),(0,0,0),[C(-2.5,0,-5,5,0,10,'rastro')])] if rastro else [])
    return monta('naco',dict(tam=(64,32),p=[P('naco',pos,(0,yaw,0),[],ps)]))
def _rastro(face,w,h,rng):
    a=DESENHO['pele_esc0'](face,w,h,rng); a[...,:3]*=.85; m=np.array([[rng.random()<.75-.6*y/h and abs(x+.5-w/2)<w/2-.4 for x in range(w)] for y in range(h)])
    a[~m,3]=0; return a
DESENHO['rastro']=_rastro
# ---- poça: ele inteiro, derretido
def _mistura(borda,k=1):
    def g(face,w,h,rng):
        if face=='baixo' or (borda and face!='cima'): return np.zeros((h,w,4))
        lz=gerar.LUZ[face]**.55; f=[rng.uniform(0,6.28) for _ in range(5)]; a=np.zeros((h,w,4)); a[...,3]=255
        for y in range(h):
            for x in range(w):
                u,v=(x+.5-w/2)/(w/2),(y+.5-h/2)/(h/2); n=math.sin(u*3.1+f[0]+1.7*math.sin(v*2.3+f[1]))+math.sin(v*3.4+f[2]+1.5*math.sin(u*2.9+f[3]))+rng.uniform(-.12,.12)
                cs=CORES['camisa' if n>1.05 else 'calca' if n<-1.0 else 'pele']; c=cs[rng.randrange(len(cs)//3,len(cs))]*k
                if borda:
                    t=math.atan2(v,u); r=math.hypot(u,v); b=.84+.08*math.sin(3*t+f[4])+.05*math.sin(5*t+f[1])+.03*math.sin(9*t+f[2])
                    if r>b: a[y,x,3]=0; continue
                    if r>b-.08: c=c*.78
                a[y,x,:3]=np.minimum(255,c*lz)
        return a
    return g
DESENHO['mist_chao']=_mistura(True); DESENHO['mist']=_mistura(False,1.06)
DESENHO['bolha_z']=lambda f,w,h,r:np.array([[(*np.minimum(255,(cor('#c5dda4') if (x==0 and y==0) else CORES['pele'][-1-r.randrange(4)]*1.12)*gerar.LUZ[f]**.5),255) for x in range(w)] for y in range(h)]).reshape(h,w,4)
def poca(k=1,bolhas=(),alto=1):
    """k: tamanho (1 = 3 blocos); alto: altura dos montes; bolhas: (x,z,tamanho)"""
    montes=[(-9,-4,14,3,11),(5,3,15,2,13),(-3,9,11,2,8),(8,-9,9,2,8),(-14,7,7,1,7)]
    ps=[P('poca_chao',(0,23.4,0),(0,0,0),[C(-24,0,-24,48,1,48,'mist_chao')])]
    for i,(x,z,w,h,d) in enumerate(montes): q=P(f'monte{i}',(x*k,24,z*k),(0,i*23,0),[C(-w/2,-h,-d/2,w,h,d,'mist'),C(-w/2+1,-h-1,-d/2+1,w-2,1,d-2,'mist')]); q['k']=(k,alto,k); ps.append(q)
    ps[0]['k']=(k,1,k)
    for i,(x,z,s) in enumerate(bolhas): ps.append(P(f'bolha{i}',(x*k,24-2*alto,z*k),(0,i*37,0),[C(-s/2,-s*.7,-s/2,s,s,s,'bolha_z')]))
    return monta('poca_zumbi',dict(tam=(256,128),p=ps))
def gotas(ls): return pontos('gotas',[(x,y,z,s,'pingo_verde') for x,y,z,s in ls])
CENAS={}
CENAS['nacos']=[
 ('1. Apanha: caem nacos',lambda:junta(zumbi(corpo=(-9,0,10),cab=(-6,0,10),bd=(-.2,.25,-1)),jogador(-34,x=2,bracos='golpe',pernas=(20,-20)),estrela(6,-8,-11),naco((20,0,-12),40,r=(30,0,20)),naco((25,12,6),200,r=(-20,0,-30)),naco((9,14,-20),90,r=(40,0,0)),gotas([(14,-3,-12,2),(17,8,-3,2),(22,18,-6,2),(12,4,-16,1),(27,4,0,1)]))),
 ('2. Os nacos rastejam de volta',lambda:junta(zumbi(),jogador(-34,x=2),naco((36,24,-16),-65,'esticado',rastro=True),naco((6,24,-22),180,'encolhido',rastro=True),naco((26,24,24),225-180,'esticado',rastro=True))),
 ('3. Chegou: ele recupera vida',lambda:junta(zumbi(corpo=(0,0,4),cab=(-4,0,3),bd=(-.1,-.15,-1)),jogador(-34,x=2),naco((17,23.5,-4),-90,'encolhido'),naco((32,24,16),-60+0,'esticado',rastro=True),coracoes([(15,-34,-2),(-13,-28,3),(20,-20,6)])))]
CENAS['desabar']=[
 ('1. Aviso: estica e balança',lambda:junta(zumbi(queda=-9,corpo=(-20,0,4),cab=(-26,0,4),bd=(-.25,-1,.10),be=((.40,-.85,.15),(.25,-.25,.6)),dedos=(.1,1,.25),perna=2),jogador(-32))),
 ('2. Cai mole em cima',lambda:junta(zumbi(queda=30,corpo=(66,0,3),cab=(30,0,6),bd=(-.30,.12,-1),be=((.35,.30,-1),(.12,.85,-.7)),fios=(0,1,-.25),perna=-10),jogador(-38,bracos='alto',r=(-14,0,0),pernas=(24,-12),cab=(-20,0,0)))),
 ('3. Errou: fica esparramado',lambda:junta(poe(esparramado(),(0,0,-6)),poca(.95,alto=.4),jogador(-34,x=-28,yaw=145,bracos='golpe',pernas=(18,-18))))]
CENAS['chance']=[
 ('1. Sem vida, derrete',lambda:junta(zumbi(corpo=(6,0,9),cab=(12,0,14),bd=(-.35,.9,-.5),k=(1.12,.62,1.12),sobe=-13,poca=False),poca(.8,alto=.8))),
 ('2. A poça borbulha',lambda:junta(poca(1,[(-9,-5,6),(7,4,5),(2,-12,4),(-14,8,3),(13,-7,3),(-2,11,3)],1),gotas([(-9,12,-5,2),(-5,8,-7,1),(8,14,4,2),(12,10,2,1),(2,15,-12,1)]))),
 ('3. Ele vai saindo dela',lambda:junta(zumbi(corpo=(8,0,6),cab=(-10,0,5),bd=(-.45,-.35,-1),k=(1.08,.92,1.08),sobe=-27,poca=False),poca(.85,[(-16,-8,4),(16,8,4),(5,-17,3)],1.1))),
 ('4. De pé, uma vez só',lambda:junta(zumbi(corpo=(16,0,9),cab=(20,0,12),bd=(-.15,.55,-1)),poca(.55,[(-9,-14,3)],.45)))]
if __name__=='__main__':
    fo=lambda c,y,p=12,E=5.4:foto_chao(c,y,E,1500,p); L=[]
    for n,ys in(('nacos',(35,)),('desabar',(90,35)),('chance',(35,))):
        cs=[(l,f()) for l,f in CENAS[n]]
        L.append(titulo({'nacos':'PEDAÇOS VIVOS','desabar':'DESABAR','chance':'ÚLTIMA CHANCE'}[n]))
        for y in ys: L.append(linha([fo(c,y) for _,c in cs],[l if y==ys[0] else '3/4' for l,_ in cs]))
        if n=='nacos': L.append(linha([foto_chao(naco((0,4,0),fase=f,rastro=r),y,14,700,18,False) for f,y,r in(('parado',35,0),('parado',90,0),('esticado',90,1),('encolhido',90,1),('esticado',35,1))],['naco parado','parado, de lado','rasteja: estica','rasteja: encolhe','de 3/4']))
    print('naco',conta(naco()[0]),'poça',conta(poca()[0]),'larg. naco',np.round((medidas(naco()[0])[1]-medidas(naco()[0])[0])/16,2))
    salva(AQUI+'/golpes-zumbi.png',L)
