#!/usr/bin/env python3
"""Três versões do Creeper, Enderman, Golem de Ferro e Golem de Neve (a primeira tentativa foi reprovada em 25/12/2026). Uso: opcoes.py <pasta> [nomes]"""
from desenho import *
N={}
def nome(k,orig,leg):
    def d(f): N[k]=(f,orig,leg); return f
    return d
PAT=('right_front_leg','left_front_leg','right_hind_leg','left_hind_leg')
def abobora(l,p=(0,0,0),r=(0,0,0)):
    k=l/16; return pc(p,r,1,bl('b:pumpkin_side',l,k=k),bl('b:pumpkin_top',l+.04,.1,l+.04,p=(0,-l/2,0),k=k),bl('b:carved_pumpkin',l+.02,l+.02,.1,p=(0,0,-l/2),k=k))
# ================= CREEPER
C='creeper/creeper'
def crp(s=1.7,corpo=(1.45,1.0,1.7),pe=(1.6,1.15,1.6),cab=1.3):
    t=m('creeper',C,s); mx(t,'body',e=corpo,p=(0,5,0)); mx(t,'head',s=cab,p=(0,5.4,-.6))
    for n in PAT: mx(t,n,e=pe,p=(-3.4 if 'right' in n else 3.4,24-6*pe[1],-5 if 'front' in n else 5))
    return t
@nome('creeper_a',('creeper','creeper/creeper'),'Creeper A: grandão')
def _(): return crp()
@nome('creeper_b',('creeper','creeper/creeper'),'Creeper B: carregado')
def _():
    t=crp(1.7,(1.35,1.05,1.6),(1.55,1.15,1.55),1.25); a=crp(1.7,(1.35,1.05,1.6),(1.55,1.15,1.55),1.25)
    def tinge(o):
        o['q']=[('creeper/creeper_armor',q) for _,q in o['q']]; o['a']=.38; o['luz']=1; o['e']=tuple(v*(1.16 if o['q'] else 1) for v in o['e']); [tinge(k) for k in o['f'].values()]
    tinge(a); O=pc(); poe(O,t,a); return O
@nome('creeper_c',('creeper','creeper/creeper'),'Creeper C: com TNT nas costas')
def _():
    t=crp(1.75,(1.55,1.0,1.8),(1.7,1.1,1.7),1.3); k=6.4/16
    def tnt(p,r=(0,0,0)): return pc(p,r,1,bl('b:tnt_side',6.4,k=k),bl('b:tnt_top',6.45,.1,6.45,p=(0,-3.2,0),k=k),bl('b:white_wool',.5,2.4,.5,p=(0,-4.2,0)))
    poe(t,tnt((-3.3,8.8,6.7)),tnt((3.3,8.8,6.7)),tnt((0,2.4,6.9)),bl('b:brown_wool',13,1.2,14.4,p=(0,11,2.8)),bl('b:brown_wool',13.2,1.2,7.8,p=(0,6.4,0))); return t
# ================= ENDERMAN
X='enderman/enderman'
def end(s=1.5,larg=1.3,braco=1.0):
    t=m('enderman',X,s); mx(t,'body',e=(larg,1.05,1.5),p=(0,-14.6,0)); mx(t,'head',s=1.08,p=(0,-13.6,0)); mx(t,'hat',s=1.08,p=(0,-13.6,0)); mx(t,'right_leg',e=(1.4,1,1.4),p=(-2.6,-5,0)); mx(t,'left_leg',e=(1.4,1,1.4),p=(2.6,-5,0))
    for sx,n in((-1,'right_arm'),(1,'left_arm')): mx(t,n,e=(1.45,braco,1.45),p=(sx*(4*larg+1.4),-13,0),r=(0,0,-sx*4))
    e=m('enderman','enderman/enderman_eyes',luz=1); k=copia(e,'head'); k['p']=[0,0,0]; k['e']=(1.01,1.01,1.02); poe(g(t,'head'),k); return t
def bloco(l,p,r=(0,0,0),lado='b:grass_block_side',topo='b:grass_block_top*7fb24a'): return pc(p,r,1,bl(lado,l,k=l/16),bl(topo,l+.05,.1,l+.05,p=(0,-l/2,0),k=l/16))
@nome('enderman_a',('enderman',X),'Enderman A: gigante calmo, carrega um bloco enorme')
def _():
    t=end(1.6,1.6,1.0)
    for sx,n in((-1,'right_arm'),(1,'left_arm')): mx(t,n,r=(-34,0,sx*3))
    poe(t,bloco(13,(0,5.6,-15.6))); return t
@nome('enderman_b',('enderman',X),'Enderman B: com plantas do End')
def _():
    t=end(1.6,1.45,1.05); P='b:chorus_plant'; F='b:chorus_flower'
    for sx,h in((-1,7),(1,10)): poe(t,pc((sx*6.4,-13.6,.6),(0,0,sx*12),1,bl(P,2.6,h,2.6,ay=1),bl(F,4.6,p=(0,-h-1.6,0),k=4.6/16),bl(P,3.4,2,2,p=(sx*2.2,-h*.5,0)),bl(F,3.6,p=(sx*4.4,-h*.5-1.4,0),k=3.6/16)))
    poe(t,bl('b:end_stone',9,2,6,p=(0,-14.4,.8))); return t
@nome('enderman_c',('enderman',X),'Enderman C: blocos flutuando em volta')
def _():
    t=end(1.6,1.45,1.05)
    for sx,n in((-1,'right_arm'),(1,'left_arm')): mx(t,n,r=(-14,0,-sx*22))
    for i,(l,la,to) in enumerate(((6,'b:grass_block_side','b:grass_block_top*7fb24a'),(5,'b:end_stone','b:end_stone'),(5.4,'b:mycelium_side','b:mycelium_top'),(4.6,'b:sand','b:sand'),(5.6,'b:podzol_side','b:podzol_top'))): a=i*2*np.pi/5+.5; poe(t,bloco(l,(np.sin(a)*17,-6+4*np.sin(i*2.1),np.cos(a)*15),(8*(-1)**i,i*33,10*(-1)**i),la,to))
    return t
# ================= GOLEM DE FERRO
G='iron_golem/iron_golem'; I='b:iron_block'
def gol(s=1.6,corpo=(1.25,1.1,1.3),braco=(1.35,1.0,1.35),perna=(1.35,1.0,1.4)):
    t=m('iron_golem',G,s); mx(t,'body',e=corpo,p=(0,-8.4,0)); mx(t,'head',s=1.1,p=(0,-8,-2.6))
    d=9*corpo[0]-9*braco[0]
    for sx,n in((-1,'right_arm'),(1,'left_arm')): mx(t,n,e=braco,p=(sx*d,-8.4,0),r=(0,0,0))
    for sx,n in((-1,'right_leg'),(1,'left_leg')): mx(t,n,e=perna,p=(sx*5.4+.3,24-13*perna[1],0))
    return t
@nome('ferro_a',('iron_golem',G),'Golem de Ferro A: mais forte, punhos grandes')
def _():
    t=gol(1.6,(1.35,1.1,1.4),(1.5,.72,1.5))
    for sx,n in((-1,'right_arm'),(1,'left_arm')): a=g(t,n); k=corta(copy.deepcopy(a),.5); k['f']={}; k['p']=[-sx*-1.0*0-sx*2.6,20,0]; k['r']=[-10,0,0]; k['e']=(1.8,.44,2.1); poe(a,k)
    return t
@nome('ferro_b',('iron_golem',G),'Golem de Ferro B: antigo, com musgo e flores')
def _():
    t=gol(1.6,(1.3,1.1,1.35),(1.4,1.0,1.45))
    for sx in(-1,1): poe(t,bl('b:moss_block',6.4,1.2,9,p=(sx*14.6,-11.8,0)),fig('b:vine*5f9a35',6,11,p=(sx*14.6,-11.6,-4.75),ay=0),fig('b:vine*5f9a35',8.6,14,p=(sx*17.7,-11.6,0),r=(0,90,0),ay=0))
    poe(t,cruz('b:poppy',7,p=(-14.4,-12.2,1)),cruz('b:dandelion',6.4,p=(14.6,-12.2,-1.6)),cruz('b:oxeye_daisy',7,p=(14.8,-12.2,2.4)),bl('b:moss_block',14,1,8,p=(0,-10.9,1.6)),cruz('b:poppy',6,p=(-7,-11.2,2.6)))
    a=mx(t,'right_arm',r=(-46,0,0)); poe(t,pc((-14.4,8.6,-21),(0,0,0),1,cruz('b:poppy',11,p=(0,0,0)))); return t
@nome('ferro_c',('iron_golem',G),'Golem de Ferro C: com armadura de blocos de ferro')
def _():
    t=gol(1.6,(1.3,1.1,1.35),(1.4,1.0,1.45)); 
    for sx in(-1,1): poe(t,bl(I,9,6,11,p=(sx*14.8,-10.4,0)),bl(I,7.4,7,10,p=(sx*14.5,17.4,0)),bl(I,9,4,9.4,p=(sx*5.7,21.8,-.4)))
    poe(t,bl(I,17,7,2,p=(0,-4.6,-8.2)),bl('b:redstone_block',3,3,.6,p=(0,-4.6,-9.3),luz=1)); return t
# ================= GOLEM DE NEVE
S='snow_golem'
def neve(s=1.8,b1=(1.45,1.15,1.45),b2=(1.35,1.1,1.35),lab=12.5):
    t=m('snow_golem',S,s); mx(t,'lower_body',e=b1); mx(t,'upper_body',e=b2,p=(0,11.4,0)); c=mx(t,'head',p=(0,2,0)); c['q']=[]; poe(c,abobora(lab,(0,-lab/2+.6,0))); return t
def nev_ori(): t=m('snow_golem',S); c=g(t,'head'); c['q']=[]; poe(c,abobora(10,(0,-4,0))); return t
@nome('neve_a',(nev_ori,),'Golem de Neve A: maior, igual ao do jogo')
def _():
    t=neve()
    for sx,n in((-1,'right_arm'),(1,'left_arm')): mx(t,n,e=(1.25,1.4,1.4),dp=(sx*1.6,1,0))
    return t
@nome('neve_b',(nev_ori,),'Golem de Neve B: braços de neve, tipo abominável')
def _():
    t=neve(1.7,(1.5,1.1,1.45),(1.65,1.2,1.5)); tira(t,'left_arm','right_arm'); W='b:snow'
    for sx in(-1,1): poe(t,pc((sx*8.4,3,0),(-14 if sx<0 else -26,0,-sx*16),1,bl(W,6.4,10,6.4,ay=0),pc((0,8.6,0),(-22,0,sx*14),1,bl(W,8.4,9,8.4,ay=0),*[bl(W,2.4,2.6,2.6,p=(-2.8+i*2.8,8.4,-3)) for i in range(3)])))
    return t
@nome('neve_c',(nev_ori,),'Golem de Neve C: com gelo e cachecol')
def _():
    t=neve(1.8,(1.45,1.15,1.45),(1.35,1.1,1.35)); IC='b:packed_ice'; R='b:red_wool'
    for sx,n in((-1,'right_arm'),(1,'left_arm')): mx(t,n,e=(1.25,1.4,1.4),dp=(sx*1.6,1,0))
    poe(t,bl(R,12.4,2.4,12.4,p=(0,2.8,0)),bl(R,3,8,1,p=(3.4,6.8,-6.8),r=(0,0,-6)),bl('b:white_wool',3.1,1.4,1.1,p=(3.8,9.8,-6.85),r=(0,0,-6)))
    for x,z,l,rz in((-6.4,1,6,-34),(6.4,1,6,34),(-4,4.6,5,-14),(4,4.6,5,14)): poe(t,espinho(l,2.4,(x,4.6,z),(-14 if z>2 else 0,0,rz),tx=IC))
    return t
if __name__=='__main__':
    sai=sys.argv[1]; os.makedirs(sai,exist_ok=True); so=sys.argv[2:]
    for k,(f,o,l) in N.items():
        if not so or k in so or k.split('_')[0] in so: linha(o[0]() if callable(o[0]) else m(*o),f(),k,sai,tam=1.4)
    for b in dict.fromkeys(k.split('_')[0] for k in N): folha(sai,f'opcoes-{b}.png',[(f'{sai}/{k}.png',N[k][2]) for k in N if k.startswith(b)])
