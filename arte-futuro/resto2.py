#!/usr/bin/env python3
"""Bichos de terra, vila e saqueadores, outros, lobo, raposa e chefes. Uso: resto2.py <pasta> [nomes ou grupos]"""
from desenho import *
import resto1; from resto1 import corrente,anel,cavalo,roda
N={}
def nome(k,orig,leg,grupo):
    def d(f): N[k]=(f,orig,leg,grupo); return f
    return d
PAT=('right_front_leg','left_front_leg','right_hind_leg','left_hind_leg')
def patas(t,e,abre=6,ns=PAT):
    for n in ns: mx(t,n,e=e,dr=(0,0,abre if 'right' in n else -abre))
# ============================================================ TERRA
@nome('lobo',('wolf','wolf/wolf'),'Lobo alfa (só pelo, sem ossos)','terra')
def _():
    X='wolf/wolf_angry'; t=m('wolf',X,3.1); mx(t,'body',e=(1.15,1.05,1.15)); J=mx(t,'upper_body',e=(1.25,1.2,1.3),dp=(0,-.6,0)); h=mx(t,'head',s=1.25,dp=(0,-2.6,-2.2),r=(8,-10,0)); patas(t,(1.35,1,1.35),3)
    for n in PAT[:2]: mx(t,n,e=(1.7,1.0,1.7))
    # juba arrepiada: tufos de pelo do próprio lobo em volta do pescoço
    b=corta(copia(t,'body'),0); b['r']=[0,0,0]
    def tufo(p,r,l,w=1): return pc(p,r,1,bl(X_,2.3*w,l*.55,2.3*w,ay=1),bl(X_,1.6*w,l*.4,1.6*w,p=(0,-l*.5,0),ay=1),bl(X2,.9*w,l*.3,.9*w,p=(0,-l*.82,0),ay=1))
    X_='b:light_gray_wool*e4dfdc'; X2='b:gray_wool'
    for camada,(z,L,inc) in enumerate(((-5.4,3.4,-8),(-3.4,4.6,-26),(-1.2,4.6,-44),(1.4,3.6,-58))):
        for i in range(9): a=-120+i*30; ra=np.radians(a); poe(t,pc((-1+np.sin(ra)*2.6,13.2-np.cos(ra)*2.4,z),(0,0,a),1,tufo((0,0,0),(inc,0,0),L*(1 if abs(a)<100 else .6))))
    for i in range(4): poe(t,tufo((-1,11.6,3+i*1.6),(-58,0,(-1)**i*10),2.8-.3*i,.8))
    mx(t,'tail',r=(72,14,0)); q=g(t,'real_tail'); q['e']=(1.7,1.25,1.7)
    for i in range(3): poe(q,pc((1,3+i*2.6,0),(150,0,0),1,tufo((0,0,0),(0,0,0),3,.8)))
    return t
@nome('raposa9',('fox','fox/fox'),'Raposa de 9 caudas','terra')
def _():
    X='fox/fox'; t=m('fox',X,2.5); cau=copia(t,'tail'); tira(t,'tail'); mx(t,'head',s=1.2,dp=(0,-1.6,-1.4),r=(6,-8,0)); patas(t,(1.2,1.05,1.2),2); h=g(t,'head'); mx(h,'right_ear',s=(1.1,2,1),dp=(0,1,0)); mx(h,'left_ear',s=(1.1,2,1),dp=(-.3,1,0))
    cau['e']=(1.05,1.55,1.05)
    for i in range(9):
        a=-72+i*18; k=copy.deepcopy(cau); k['p']=[-4,0,1.5]; k['r']=[0,0,0]; l=.92+.16*np.cos(np.radians(a)); poe(t,pc((0,16,4.4),(0,0,a),1,pc((0,0,0),(146+abs(a)*.12,0,0),l,k),cruz('b:soul_fire_0',4.6,5.4,p=(0,-19.4*l,9*l),luz=1)))
    for sx in(-1,0,1): poe(h,bl('b:gold_block',.7,2 if sx==0 else 1.4,.3,p=(1+sx*1.4,-1,-5.1),luz=1))
    return t
def felino(tx,s): t=m('cat' if 'ocelot' not in tx else 'ocelot',tx,s); return t
@nome('gato',('cat','cat/all_black'),'Gato (nekomata)','terra')
def _():
    X='cat/all_black'; t=felino(X,3.1); mx(t,'body',e=(1.3,1,1.25)); h=mx(t,'head',s=1.35,dp=(0,-1.5,-.6)); patas(t,(1.35,1.05,1.35),3); q=corta(copia(t,'tail1'),0); tira(t,'tail1','tail2')
    for sx in(-1,1): q2=copy.deepcopy(q); q2['e']=(1.6,.62,1.6); poe(t,pc((sx*1,13.6,7),(0,0,0),1,corrente(q2,5,4.7,(24,0,sx*6),.96,(112,sx*-24,0),ponta=(cruz('b:soul_fire_0',5,6,p=(0,4,0),r=(180,0,0),luz=1),))))
    for i in range(7): poe(t,pc((0,12.6,-5+i*1.7),(-34,0,0),1,bl('b:black_wool',1.6,3.4-abs(i-2)*.4,1.4,ay=1)))
    for sx in(-1,1): poe(h,bl('b:emerald_block',1.1,.8,.2,p=(sx*1.4,-.4,-3.1),luz=1),dente(1.9,.55,(sx*.9,1.6,-3.7)))
    return t
@nome('jaguatirica',('ocelot','cat/ocelot'),'Jaguatirica','terra')
def _():
    X='cat/ocelot'; t=felino(X,3.2); mx(t,'body',e=(1.6,1,1.45),dp=(0,-.6,0)); h=mx(t,'head',s=1.6,dp=(0,-1.4,-1),r=(6,-8,0)); 
    for n in PAT: mx(t,n,e=(2,1.05,1.9),dr=(0,0,4 if 'right' in n else -4),dp=(-.5 if 'right' in n else .5,0,0))
    mx(t,'tail1',e=(1.7,1,1.7),r=(70,0,0)); mx(t,'tail2',e=(1.6,1,1.6),r=(118,0,0),p=(0,17.5,15.2))
    for sx in(-1,1): poe(h,dente(4.6,.95,(sx*1.05,1.4,-3.5),(-8,0,0)))
    for i in range(9): a=-120+i*30; ra=np.radians(a); poe(t,pc((np.sin(ra)*2.6,14-np.cos(ra)*2.6,-9.4),(0,0,a),1,pc((0,0,0),(-24,0,0),1,bl('b:jungle_leaves*5fa33a',2.6,3.6,1.2,ay=1))))
    return t
@nome('panda',('panda','panda/panda'),'Panda','terra')
def _():
    X='panda/aggressive_panda'; t=m('panda',X,1.6); mx(t,'body',r=(38,0,0),p=(0,2,3),e=(1.25,1.0,1.4)); h=mx(t,'head',p=(0,-12,-12),s=1.15,r=(4,8,0))
    mx(t,'right_front_leg',p=(-13,-7,-9),r=(-34,0,22),e=(1.7,2.0,1.7)); mx(t,'left_front_leg',p=(13,-7,-9),r=(-86,-16,0),e=(1.7,2.0,1.7)); mx(t,'right_hind_leg',p=(-9,14,4),r=(-20,14,0),e=(1.8,1.1,1.8)); mx(t,'left_hind_leg',p=(9,14,4),r=(-20,-14,0),e=(1.8,1.1,1.8))
    B='b:bamboo_block'; poe(t,pc((12,-6,-28),(12,0,24),1,bl(B,4.4,46,4.4),*[bl('b:bamboo_large_leaves',.1,.1,.1)],*[fig('b:bamboo_large_leaves',13,13,p=(3,-16+i*9,0),r=(0,i*70,0)) for i in range(3)]))
    for x,y,z,l in((-6,-10,8,14),(0,-12,7,18),(6,-9,9,13)): poe(t,bl(B,2.4,l,2.4,p=(x,y+4,z),r=(-26,0,x*3),ay=1),pc((x,y-l+8,z+5),(0,0,0),1,cruz('b:bamboo_large_leaves',10)))
    return t
@nome('urso_polar',('polar_bear','bear/polarbear'),'Urso-polar','terra')
def _():
    X='bear/polarbear'; I='b:packed_ice'; t=m('polar_bear',X,1.75); mx(t,'body',r=(48,0,0),p=(-2,8,8),e=(1.25,1,1.3)); h=mx(t,'head',p=(0,-10.6,-12),s=1.35,r=(6,-8,0))
    mx(t,'right_front_leg',p=(-10.5,-6,-8),r=(-40,0,16),e=(1.9,1.75,1.9)); mx(t,'left_front_leg',p=(9.5,-6,-8),r=(-104,-6,0),e=(1.9,1.75,1.9)); mx(t,'right_hind_leg',p=(-6,12,6),e=(1.7,1.2,1.4)); mx(t,'left_hind_leg',p=(6,12,6),e=(1.7,1.2,1.4))
    for n in('right_front_leg','left_front_leg'): poe(g(t,n),*[espinho(5,1.7,(x,17,-3),(168,0,0),tx=I) for x in(-2.4,0,2.4)],bl(I,8.4,4,8.4,p=(0,6,0)))
    for x,y,z,l,rx,rz in((-5,-8,-1,12,-34,-20),(0,-9,-1,15,-36,0),(5,-8,-1,12,-34,20),(-5,-1,6,9,-60,-20),(5,-1,6,9,-60,20),(0,1,8,10,-66,0)): poe(t,espinho(l,3.6,(x-1,y,z),(rx,0,rz),tx=I))
    poe(h,*[dente(2,.8,(x,3.4,-6)) for x in(-1.6,1.6)]); return t
@nome('camelo',('camel','camel/camel'),'Camelo','terra')
def _():
    t=m('camel','camel/camel',1.35); tira(t,'saddle','bridle','reins'); b=mx(t,'body',e=(1.3,1.1,1.1),dp=(0,-1,0)); k=copia(b,'hump'); mx(b,'hump',s=(1.35,1.9,1.05),p=(0,-12,-16)); 
    for z,s in((-5,2.3),(5,1.7)): q=copy.deepcopy(k); q['p']=[0,-12,z-4]; q['s']=(1.3,s,.95); poe(b,q)
    mx(b,'head',s=1.15,dp=(0,0,-3)); patas(t,(1.5,1,1.5),2); C='b:cactus_side'
    for x,y,z,h in((0,-19.4,-15.6,12),(1,-21.6,-9,15),(-1,-18.4,1,10)): poe(b,bl(C,3.8,h,3.8,p=(x,y,z),ay=1),bl('b:cactus_top',3.8,.3,3.8,p=(x,y-h,z)),bl(C,6,2.4,2.4,p=(x+3,y-h*.45,z)),bl(C,2.4,4,2.4,p=(x+5,y-h*.45,z),ay=1),bl('b:pink_concrete',1.8,1.4,1.8,p=(x,y-h-.7,z)))
    for sx in(-1,1): poe(b,bl('b:red_terracotta',.6,11,18,p=(sx*10,-5,-10)),*[bl('b:orange_terracotta',.8,1.6,18,p=(sx*10,-8+i*5,-10)) for i in range(3)])
    poe(b,bl('b:sand',19,1.6,20,p=(0,-13.4,-10))); return t
@nome('lhama',('llama','llama/creamy'),'Lhama','terra')
def _():
    t=m('llama','llama/creamy',1.6); tira(t,'right_chest','left_chest'); H=copia(t,'head'); mx(t,'body',e=(1.35,1,1.3)); h=mx(t,'head',s=1.15,p=(0,-13,-8)); patas(t,(1.4,1,1.4),2); W='b:white_wool*efe3c4'
    for i in range(5): poe(t,bl(W,10.4-i*.5,5.4,9.4-i*.4,p=(np.sin(i*1.1)*.8,5-i*4.6,-8.6+i*.3),r=(0,i*14,(-1)**i*4)))
    for i,(x,z) in enumerate([(a,b) for a in(-5.6,0,5.6) for b in(-6,0,6,10)]): poe(t,bl(W,6.6,5,6.6,p=(x,-1.4,z+1),r=(i*7%12-6,i*23,i*11%14-7)))
    for sx in(-1,1): poe(t,bl('b:cyan_wool',.8,12,12,p=(sx*8.8,4,2)),bl('b:yellow_wool',1,2,12,p=(sx*8.8,1,2)),bl('b:red_wool',1,2,12,p=(sx*8.8,6,2)),*[bl('b:red_wool',1,3,1.4,p=(sx*8.8,11.4,-2+i*4)) for i in range(3)])
    poe(h,bl(W,8.6,4,6.4,p=(0,-19.4,-2)),pc((0,-9.5,-13),(20,0,0),1,bl('b:light_blue_concrete',3,3,6,p=(0,1,-4),luz=1))); return t
@nome('burro',('donkey','horse/donkey'),'Burro','terra')
def _():
    t=cavalo('horse/donkey',1.6,'donkey'); tira(t,'right_chest','left_chest'); h=mx(t,'head_parts',s=1.25,r=(24,0,0)); mx(h,'right_ear',s=(1.7,2.5,1.3),r=(10,0,-26)); mx(h,'left_ear',s=(1.7,2.5,1.3),r=(10,0,26)); mx(t,'body',e=(1.15,1,1)); patas(t,(1.35,1,1.35),3); P='b:barrel_side'
    def bau(x,y,z,l,r=0,tx='b:oak_planks'): return pc((x,y,z),(0,r,0),1,bl(tx,l,l*.8,l*.8),bl('b:dark_oak_planks',l+.4,1,l*.8+.4,p=(0,-l*.12,0)),bl('b:iron_block',1.6,2.2,.6,p=(0,-l*.08,-l*.4-.3)))
    poe(t,bau(0,-1.4,-1,13),bau(1,-10,-1,10,14,'b:spruce_planks'),bau(-1,-16.8,0,7.4,-12,'b:birch_planks'),bl('b:lantern',.1,.1,.1),*[pc((sx*9,8,-1),(0,90,0),1,bl(P,9,10,7),bl('b:barrel_top',9.1,.5,7.1,p=(0,-5,0))) for sx in(-1,1)],bl('b:hay_block_side',9,6,6,p=(0,1,10),r=(0,6,0)))
    return t
@nome('mula',('mule','horse/mule'),'Mula','terra')
def _():
    t=cavalo('horse/mule',1.75,'mule'); tira(t,'right_chest','left_chest'); mx(t,'body',e=(1.4,1.2,1.05),dp=(0,-1,0)); h=mx(t,'head_parts',s=1.3,r=(46,0,0),dp=(0,-1,0)); mx(h,'right_ear',s=(1.4,1.7,1.2)); mx(h,'left_ear',s=(1.4,1.7,1.2)); I='b:iron_block'
    for n in PAT: sx=-1 if 'right' in n else 1; k=mx(t,n,e=(1.75,1,1.75),dp=(sx*1,0,0)); poe(k,bl(I,8.4,3.6,8.6,p=(-sx*-1.0*0+ (1.75 if sx<0 else -1.75),8.4,0)))
    poe(h,bl(I,7,6,1,p=(0,-8.6,-7.6)),espinho(6,2,(0,-10,-7.4),(70,0,0),tx=I)); poe(t,bl(I,15,8,6,p=(0,7,-13)),bl('b:anvil',9,3,14,p=(0,-1,0)),*[bl('b:chain',.1,.1,.1)],*[bl('b:brown_wool',14.8,13.4,2.4,p=(0,8,z)) for z in(-6,6)]); return t
@nome('sniffer',('sniffer','sniffer/sniffer'),'Sniffer','terra')
def _():
    X='sniffer/sniffer'; t=m('sniffer',X,1.15); b=mx(t,'body',e=(1.1,1.1,1.05)); h=mx(b,'head',s=1.2,dp=(0,-1,-1)); mx(h,'nose',e=(1.3,2.6,1.3)); mx(h,'right_ear',s=(1,1.4,1.4)); mx(h,'left_ear',s=(1,1.4,1.4)); A='b:cherry_log'
    for i,(x,z) in enumerate([(a,c) for a in(-9,0,9) for c in(-14,-5,4,13)]): poe(b,bl('b:moss_block',10,3+i%3,10,p=(x,-17,z),r=(0,i*17,0)))
    poe(b,pc((2,-17,4),(0,0,4),1,bl(A,5,18,5,ay=1),bl('b:cherry_leaves',24,9,24,p=(0,-19,0)),bl('b:cherry_leaves',15,6,15,p=(2,-26,1),r=(0,30,0)),bl('b:cherry_leaves',9,5,9,p=(-13,-15,4))))
    for i,(x,z) in enumerate(((-10,-14),(8,-15),(-11,0),(11,14),(-8,14),(0,-17))): poe(b,cruz(('b:torchflower','b:pitcher_crop_top_stage_4')[i%2],11,p=(x,-18,z)))
    for sx in(-1,1): poe(b,*[fig('b:cave_vines_lit',9,13,p=(sx*14.6,-10,z),r=(0,90,0),ay=0) for z in(-10,8)])
    return t
@nome('coguvaca',('mooshroom','cow/red_mooshroom'),'Coguvaca','terra')
def _():
    t=m('mooshroom','cow/red_mooshroom',1.75); mx(t,'body',e=(1.3,1.05,1.3)); h=mx(t,'head',s=1.25,dp=(0,-1,-2),r=(8,0,0)); patas(t,(1.6,1,1.6),4); R='b:red_mushroom_block'; C='b:mushroom_stem'
    def cog(p,r,l,h,tx=R): return pc(p,r,1,bl(C,l*.34,h,l*.34,ay=1),bl(tx,l,l*.34,l,p=(0,-h,0)),bl(tx,l*.72,l*.26,l*.72,p=(0,-h-l*.24,0)),bl('b:mushroom_block_inside',l*.94,.3,l*.94,p=(0,-h+l*.18,0)))
    poe(t,cog((0,3,2),(-4,0,4),21,13),cog((-6,4,-6),(6,0,-24),9,8),cog((6,4,10),(-14,0,24),10,8,'b:brown_mushroom_block'),cog((7,6,-5),(8,0,40),6,6)); poe(h,cog((0,-4,-3),(-6,0,8),8,4)); return t
@nome('papagaio',('parrot','parrot/parrot_red_blue'),'Papagaio','terra')
def _():
    X='parrot/parrot_red_blue'; t=m('parrot',X,4.4); mx(t,'body',e=(1.35,1.1,1.4),r=(28,0,0),dp=(0,-.8,0)); h=mx(t,'head',s=1.35,dp=(0,-1.6,-.4)); f=copia(h,'feather'); tira(h,'feather'); mx(h,'beak1',s=(1.5,1.7,1.7)); mx(h,'beak2',s=(1.5,1.6,1.6))
    for i,(rx,s) in enumerate(((36,1.2),(12,1.6),(-14,1.8),(-40,1.6))): k=copy.deepcopy(f); k['p']=[0,-2,.2+i*.3]; k['r']=[rx,0,0]; k['s']=(1,s,1); poe(h,k)
    a=copia(t,'left_wing')
    for sx,n in((-1,'right_wing'),(1,'left_wing')): w=mx(t,n,e=(1,1.5,1.3),r=(0,0,-sx*62),dp=(sx*.4,-.6,0)); k=copy.deepcopy(w); k['p']=[0,6.6,.6]; k['r']=[0,0,-sx*22]; k['e']=(.9,1.5,1.7); poe(w,k); [poe(k,bl(f'b:{c}_wool',.4,4+i*.6,.9,p=(0,5,-1.6+i*1.2),ay=0)) for i,c in enumerate(('yellow','lime','light_blue','blue'))]
    tl=g(t,'tail'); tl['e']=(1,.1,1)
    for i,c in enumerate(('red','orange','yellow','lime','light_blue','blue','red')): poe(t,pc((0,21,1.4),(58,0,(i-3)*13),1,bl(f'b:{c}_wool',1,9-abs(i-3)*.9,.35,ay=0),bl('b:blue_wool',.7,1.4,.4,p=(0,8.4-abs(i-3)*.9,0),ay=0)))
    return t
# ============================================================ VILA E SAQUEADORES
def ilag(tx,s,k): t=m(k,tx,s); tira(t,'arms','hat'); return t
@nome('vendedor',('wandering_trader','wandering_trader'),'Vendedor Ambulante','vila')
def _():
    t=m('wandering_trader','wandering_trader',1.65); mx(t,'body',e=(1.35,1,1.5)); h=mx(t,'head',s=1.15,p=(0,.6,-3)); mx(t,'arms',e=(1.35,1,1.2)); P='b:spruce_planks'; L='b:oak_log'
    poe(t,pc((0,-6,11),(4,0,0),1,bl(P,20,28,11),bl('b:barrel_side',9,9,9,p=(-5,-18.4,0)),bl('b:oak_planks',9,7,8,p=(5.4,-17.4,0)),bl('b:iron_block',1.4,2,.6,p=(5.4,-17,-4.2)),bl('b:purple_wool',24,5,6,p=(0,-25,0),r=(0,0,0)),bl('b:blue_wool',5,13,12,p=(-12,2,0)),bl('b:orange_wool',5,11,12,p=(12,4,0)),bl('b:bookshelf',12,12,.6,p=(0,4,5.7)),
        *[pc((sx*13,-18,-8),(0,0,0),1,bl(L,1.4,1.4,16,p=(0,-6,4)),bl('b:chain',.1,.1,.1),fig('b:chain',3,5,p=(0,-5.6,-2),uv=(0,0,3/16,5/16),ay=0),bl('b:shroomlight',4,5,4,p=(0,2,-2),luz=1),bl('b:iron_block',4.6,1,4.6,p=(0,-1,-2))) for sx in(-1,1)],cruz('b:blue_orchid',8,p=(6,-20.8,0))))
    poe(t,bl('b:emerald_block',4,4,1.4,p=(0,9,-6.2),luz=1)); return t
@nome('bruxa',('witch','witch'),'Bruxa','vila')
def _():
    X='witch'; t=m('witch',X,1.7); mx(t,'body',e=(1.5,1,1.6)); h=mx(t,'head',s=1.2,p=(0,.4,-4),r=(8,0,0)); mx(h,'nose',e=(1.5,1.7,1.6)); c=mx(h,'hat',s=(1.25,1.5,1.25),p=(-6.2,-10,-6.2)); mx(c,'hat2',s=(1,2,1)); mx(c,'hat3',s=(1,1.6,1),r=(-14,0,10)); mx(t,'arms',e=(1.4,1,1.2))
    V='b:lime_stained_glass'; poe(t,pc((0,0,-13),(0,0,0),1,bl('b:cauldron_side',13,11,13,p=(0,16,0)),bl('b:lime_concrete',11.4,1,11.4,p=(0,10.8,0),luz=1),*[bl('b:slime_block',l,l,l,p=(x,y,z),luz=1,a=.85) for x,y,z,l in((-3,8.6,-2,3),(3,9,1,2.4),(0,4.6,2,2),(-4,3,1,1.4),(2,.6,-1,1.2))]))
    for i,c_ in enumerate(('magenta','light_blue','orange','red','lime')): poe(t,bl(f'b:{c_}_concrete',2.2,2.6,2.2,p=(-7+i*3.5,11.4,-6.6),luz=1),bl('b:oak_planks',1,1.2,1,p=(-7+i*3.5,9.6,-6.6)))
    poe(t,pc((9,-2,-10),(20,0,14),1,bl('b:dark_oak_log',1.6,34,1.6),bl('b:hay_block_side',6,9,6,p=(0,18,0)))); return t
@nome('saqueador',('pillager','illager/pillager'),'Saqueador','vila')
def _():
    X='illager/pillager'; t=ilag(X,1.7,'pillager'); mx(t,'body',e=(1.55,1,1.7)); mx(t,'head',s=1.1,p=(0,.6,-1),r=(4,-8,0)); mx(t,'right_arm',p=(-7.6,3,-1),r=(-78,-10,0),e=(1.6,1.1,1.6)); mx(t,'left_arm',p=(7.6,3,-1),r=(-70,34,0),e=(1.5,1.1,1.5)); mx(t,'right_leg',p=(-3,12,0),e=(1.5,1,1.5)); mx(t,'left_leg',p=(3,12,0),e=(1.5,1,1.5)); O='b:dark_oak_planks'; I='b:iron_block'
    b=pc((-5,1,-13),(0,-4,0),1,bl(O,4,4,26),bl(I,5,5,3,p=(0,0,-11)),pc((0,-1,-11),(0,0,0),1,*[pc((sx*2,0,0),(0,sx*-22,0),1,bl(O,13,2.4,2.4,p=(sx*6.5,0,0)),pc((sx*13,0,0),(0,sx*-22,0),1,bl(O,8,2,2,p=(sx*4,0,0)),espinho(3,1.6,(sx*8,0,0),(0,0,sx*90),tx=I))) for sx in(-1,1)]),*[bl('b:white_wool',.4,.4,21,p=(sx*9,-1,1),r=(0,sx*62,0)) for sx in(-1,1)],bl('b:spruce_log',1.6,1.6,28,p=(0,-3,-5)),espinho(7,3,(0,-3,-18),(-90*-1,0,0),tx=I)); poe(t,b)
    poe(t,pc((0,2,8),(0,0,0),1,bl('b:spruce_planks',1.6,46,1.6,p=(5,-14,0)),bl('b:gray_wool',15,24,.8,p=(5,-24,0)),bl('b:white_wool',9,9,1,p=(5,-26,0)),bl('b:black_wool',2,2,1.2,p=(3,-27,0)),bl('b:black_wool',2,2,1.2,p=(7,-27,0)),bl('b:black_wool',4,1.4,1.2,p=(5,-23.6,0)),bl('b:brown_wool',9,14,5,p=(-3,2,-1)),*[bl('b:spruce_log',1,12,1,p=(-6+i*2,-6,-1),r=(0,0,-8+i*5)) for i in range(4)])); return t
@nome('vindicador',('vindicator','illager/vindicator'),'Vindicador','vila')
def _():
    X='illager/vindicator'; t=ilag(X,1.8,'vindicator'); mx(t,'body',e=(1.75,1,1.9),r=(8,0,0),dp=(0,-1,0)); mx(t,'head',s=1.08,p=(0,0,-3.4),r=(8,8,0)); mx(t,'right_arm',p=(-8.6,1.6,-1),r=(-152,0,10),e=(1.9,1.15,1.9)); mx(t,'left_arm',p=(8.6,1.6,-1),r=(-30,0,-12),e=(2,1.2,2)); mx(t,'right_leg',p=(-3.4,12,1),e=(1.6,1,1.6),r=(-6,0,3)); mx(t,'left_leg',p=(3.4,12,1),e=(1.6,1,1.6),r=(8,0,-3)); I='b:iron_block'
    poe(t,pc((-9.5,-10,-8),(26,0,-14),1,bl('b:dark_oak_log',2.2,38,2.2,p=(0,-4,0)),*[pc((0,-18,0),(0,a,0),1,bl(I,2,9,8,p=(0,0,-5)),bl(I,1.4,13,3.4,p=(0,0,-10)),bl('b:quartz_block_side',.8,15,1.6,p=(0,0,-12.2))) for a in(0,180)],espinho(5,2.2,(0,-22.4,0),tx=I)))
    for sx in(-1,1): poe(t,pc((sx*9.4,-1.4,0),(0,0,sx*14),1,bl(I,9,4,9),espinho(5,2.2,(0,-1.6,0),(0,0,sx*20),tx=I)))
    poe(t,bl('b:chiseled_polished_blackstone',8,8,1.6,p=(0,6,-6.4),r=(8,0,0))); return t
@nome('evocador',('evoker','illager/evoker'),'Evocador','vila')
def _():
    X='illager/evoker'; t=ilag(X,1.75,'evoker'); mx(t,'body',e=(1.35,1,1.5)); mx(t,'head',s=1.12,p=(0,.4,-2)); mx(t,'right_arm',p=(-6.6,2.6,0),r=(-14,0,118),e=(1.4,1.2,1.4)); mx(t,'left_arm',p=(6.6,2.6,0),r=(-14,0,-118),e=(1.4,1.2,1.4)); mx(t,'right_leg',p=(-2.6,12,0),e=(1.3,1,1.3)); mx(t,'left_leg',p=(2.6,12,0),e=(1.3,1,1.3)); p=m('evoker_fangs','illager/evoker_fangs')
    for i,(x,y,z) in enumerate(((-17,-6,-6),(17,-6,-6),(0,-22,2))): poe(t,pc((x,y,z),(0,-x*1.4,0),1,it('totem_of_undying',11,luz=1),bl('b:gold_block',.1,.1,.1)))
    for a in range(5): x,z=((-14,-12),(-6,-16),(3,-17),(11,-14),(16,-6))[a]; poe(t,pc((x,24,z),(0,a*18-36,0),1,*[pc((0,0,0),(0,r,0),1,bl('b:bone_block_side',5,8,2.6,p=(0,0,2.6),r=(-22,0,0),ay=1),*[espinho(4,1.2,(q,-6.6,1.4),(24,0,0)) for q in(-1.6,0,1.6)]) for r in(0,180)]))
    poe(t,*anel(10,11,lambda x,z,a: bl('b:gold_block',2,2,.8,p=(x,5+z*.1,z),r=(0,a,45),luz=1))); return t
@nome('vex',('vex','illager/vex'),'Vex','vila')
def _():
    X='illager/vex_charging'; t=m('vex',X,3.6); r=g(t,'root'); mx(r,'head',s=1.2,dp=(0,.2,-.6)); b=mx(r,'body',e=(1.35,1.1,1.3)); mx(b,'right_arm',e=(1.5,1.5,1.5),r=(-104,-12,0),dp=(-.6,0,0)); mx(b,'left_arm',e=(1.5,1.5,1.5),r=(-22,0,-24),dp=(.6,0,0))
    for sx,n in((-1,'right_wing'),(1,'left_wing')): w=mx(b,n,s=(1,2.2,2),r=(14,sx*52,0)); k=copy.deepcopy(w); k['s']=(1,1.5,1.5); k['p']=[sx*.4,3.4,1]; k['r']=[-26,sx*40,0]; poe(b,k)
    a=g(b,'right_arm'); poe(a,pc((-.3,5.2,-.4),(90,0,0),1,bl('b:dark_oak_planks',.9,3,.9),bl('b:iron_block',5,1,1.4,p=(0,-2,0)),bl('b:iron_block',2.2,13,.8,p=(0,-8.6,0)),espinho(4.4,2.2,(0,-15,0),tx='b:iron_block')))
    for sx in(-1,1): poe(g(r,'head'),espinho(3.4,1,(sx*1.7,-4.6,0),(-12,0,sx*26),tx='b:amethyst_block',luz=1))
    return t
@nome('devastador',('ravager','illager/ravager'),'Devastador','vila')
def _():
    X='illager/ravager'; t=m('ravager',X,1.25); mx(t,'body',e=(1.35,1.1,1.25)); n=g(t,'neck'); h=mx(n,'head',s=1.2,r=(8,0,0)); I='b:iron_block'; K='b:polished_blackstone_bricks'
    for q,sx in(('right_horn',-1),('left_horn',1)): mx(h,q,s=1.7,r=(76,0,sx*24),dp=(sx*1,3,0))
    for q in PAT: mx(t,q,e=(1.6,1,1.6),dp=(-2.4 if 'right' in q else 2.4,0,0)); poe(g(t,q),bl(I,13.6,6,13.6,p=(0,26,0)),*[espinho(4,2,(x,34.6,-6.4),(100,0,0),tx=I) for x in(-4,0,4)])
    poe(h,bl(K,17,7,3,p=(0,-17,-14.4)),espinho(13,5,(0,-9,-15),(66,0,0),tx=I)); 
    for i in range(5): poe(t,espinho(13-abs(i-1)*1.6,5,(0,-13+abs(i-1)*.6,-6+i*7),(-24,0,0),tx=I))
    for sx in(-1,1): poe(t,bl(K,2.4,16,26,p=(sx*13,-3,8)),*[espinho(6,2.6,(sx*14,-5,-1+i*8),(0,0,sx*84),tx=I) for i in range(3)])
    return t
# ============================================================ OUTROS
@nome('slime',('slime','slime/slime'),'Slime','outros')
def _():
    X='slime/slime'; t=pc((0,0,0),(0,0,0),1); o=m('slime#outer',X,1,a=.5); c=copia(o,'cube'); c['p']=[0,0,0]; c['a']=.42; f=[x[1] for x in c['q']]
    corpo=pc((0,0,0),(0,0,0),4.6); corpo['p']=[0,-86,0]; poe(corpo,c); poe(t,corpo); O=m('slime',X,1)
    for n in('right_eye','left_eye'): k=copia(O,n); k['p']=[0,0,0]; k['s']=(1,1,1.0); poe(corpo,pc((0,0,-.9),(0,0,0),1,k))
    es=m('skeleton','skeleton/skeleton',.95,p=(-5,2,3)); es['r']=[20,30,24]; poe(t,es); po=m('pig','pig/pig',.8,p=(8,-13,4)); po['r']=[-20,-60,-30]; poe(t,po); poe(t,pc((9,12,-6),(20,30,20),1,it('iron_sword',12)),pc((-9,-10,-5),(0,-20,40),1,it('bone',9)))
    poe(t,*[bl('b:gold_block',l,h,l,p=(x,y,z)) for l,h,x,y,z in((16,3,0,-23.5,0),)],*[espinho(5.4,3,(x,-25,z),tx='b:gold_block') for x in(-6.5,0,6.5) for z in(-6.5,6.5)],*[bl('b:emerald_block',2,2,.6,p=(x,-23.4,-8.2),luz=1) for x in(-5,0,5)])
    for x,z,s in((-22,-6,1.1),(20,-10,.9)): d=m('slime#outer',X,s,p=(x,24-24*s,z)); poe(t,d); e=m('slime',X,s,p=(x,24-24*s,z-.6*s)); poe(t,tira(e,'cube'))
    return t
@nome('aranha_caverna',('cave_spider','spider/cave_spider'),'Aranha das Cavernas','outros')
def _():
    X='spider/cave_spider'; t=m('spider',X,1.6); mx(t,'body1',s=(1.15,1.5,1.2),r=(28,0,0),dp=(0,-3,1)); h=mx(t,'head',s=.95); base={s:copia(t,s+'_front_leg') for s in('left','right')}; V='b:lime_concrete'
    for k in[k for k in t['f'] if 'leg' in k]: del t['f'][k]
    for i,(ry,z) in enumerate(((34,-2),(12,0),(-12,2),(-34,4))):
        for sx,n in((-1,'right'),(1,'left')): k=copy.deepcopy(base[n]); k['p']=[sx*3.4,14,z]; k['r']=[0,sx*ry,-sx*48]; k['e']=(1.1,.9,.9); q=copy.deepcopy(k); q['p']=[sx*16,0,0]; q['r']=[0,0,sx*106]; q['e']=(1.35,.7,.7); poe(q,espinho(3,1.1,(sx*19.5,0,0),(0,0,sx*90),tx='b:slime_block')); poe(k,q); poe(t,k)
    poe(t,*[bl(V,l,l,l,p=(x,y,z),r=(20,y*20,0),luz=1) for x,y,z,l in((-3.6,4.4,10,4.6),(3.4,4,9,4),(0,2.4,13,5),(-3,7,16,3.6),(3.4,7,15,4))]); 
    for sx in(-1,1): poe(h,pc((sx*2,2.4,-8),(0,0,0),1,espinho(5,1.7,(0,0,0),(188,0,sx*-6)),bl(V,1,1.4,1,p=(0,5.4,-.6),luz=1)))
    return t
@nome('endermite',('endermite','endermite'),'Endermite','outros')
def _():
    X='endermite'; t=m('endermite',X); s=[copia(t,'segment%d'%i) for i in range(4)]; O=pc((0,0,0),(0,0,0),3.4); A='b:amethyst_block'
    for i,(x,y,z,rx,e) in enumerate(((0,8.6,-6,-10,1.25),(0,10.4,-2,30,1.4),(.6,14.4,.6,62,1.45),(1.4,18.6,3,34,1.4),(2,20.6,7,0,1.25),(1,21,11,0,1.05),(-1,21.4,14.6,0,.85),(-3.4,21.8,17.4,0,.62))):
        k=copy.deepcopy(s[1]); k['p']=[0,-2,0]; k['e']=(e,e,1); poe(O,pc((x,y,z),(rx,-x*6 if i>4 else 0,0),1,k,espinho(3.2*e,1.3*e,(0,-1.8*e,.4),(-24,0,0),tx=A,luz=1),*[espinho(2,.7,(sx*3*e,1.4*e,0),(0,0,sx*120),tx='b:end_stone') for sx in(-1,1)]))
    c=copy.deepcopy(s[0]); c['p']=[0,7.4,-9.2]; c['e']=(1.8,1.7,1.7); poe(O,c,bl('b:purple_concrete',4,2.4,.5,p=(0,10,-10.8),luz=1),*[espinho(2.2,.7,(sx*(2.4-i*.0),10.2+i*1.1,-10.8),(0,0,-sx*96),tx='b:end_stone') for sx in(-1,1) for i in(0,1)],*[bl('b:magenta_concrete',.9,.9,.4,p=(sx*2.2,8.2,-11.1),luz=1) for sx in(-1,1)]); return O
@nome('silverfish',('silverfish','silverfish'),'Silverfish','outros')
def _():
    X='silverfish'; o=m('silverfish',X); O=pc((0,0,0),(0,0,0),2.7); s2=copia(o,'segment2'); s0=copia(o,'segment0'); la=copia(o,'layer0'); P=('b:stone_bricks','b:cracked_stone_bricks','b:mossy_stone_bricks')
    tr=((0,9,-7,-14,1.2),(0,11,-3,24,1.3),(0,14.6,-.6,56,1.35),(.6,18.4,2,30,1.35),(1.8,19.8,6,0,1.3),(2.6,20,10,0,1.2),(2,20.2,14,0,1.1),(0,20.6,17.6,0,.95),(-2.4,21,20.8,0,.8),(-5,21.6,23.6,0,.6))
    for i,(x,y,z,rx,e) in enumerate(tr):
        k=copy.deepcopy(s2); k['p']=[0,-2,0]; k['e']=(e,e,1.35); poe(O,pc((x,y,z),(rx,0 if i<5 else (i-4)*9,0),1,k,bl(P[i%3],7*e,1.8*e,4.2,p=(0,-2.6*e,0),r=(-10,0,0)),*[pc((sx*3*e,1*e,0),(0,0,-sx*20),1,bl('b:light_gray_wool',3.6*e,.8,.8,p=(sx*1.6*e,0,0)),bl('b:light_gray_wool',.7,3*e,.7,p=(sx*3.3*e,1.2*e,0))) for sx in(-1,1)]))
    c=copy.deepcopy(s0); c['p']=[0,6.8,-11]; c['e']=(2.2,2.2,1.9); poe(O,c,bl(P[0],7,2.2,4.4,p=(0,6.4,-10.6),r=(8,0,0)),*[espinho(3.6,1,(sx*2.2,11,-12.4),(150,0,-sx*22)) for sx in(-1,1)],*[bl('b:redstone_block',.9,.9,.3,p=(sx*1.8,8.8,-13),luz=1) for sx in(-1,1)],*[pc((sx*1.6,6,-12),(50,0,sx*24),1,bl('b:light_gray_wool',.5,7,.5,ay=1)) for sx in(-1,1)]); return O
@nome('shulker',('shulker','shulker/shulker'),'Shulker','outros')
def _():
    X='shulker/shulker'; t=m('shulker',X,1.7); L=copia(t,'lid'); mx(t,'lid',p=(0,12,2),r=(-16,0,0),e=(1.12,1,1.12)); mx(t,'base',e=(1.25,1.1,1.25)); h=mx(t,'head',p=(0,1.4,-.4),s=1.75); K='b:purpur_block'; Q='b:purpur_pillar'; E='b:end_rod'
    for sx in(-1,1):
        for sz in(-1,1): poe(t,pc((sx*9.4,24,sz*9.4),(0,0,0),1,bl(Q,4.6,14,4.6,ay=1),bl(K,6,2,6,p=(0,-14,0),ay=1),espinho(5,2.6,(0,-15.6,0),tx=K)))
    L2=copy.deepcopy(L); T=pc((0,-3.4,3.4),(-16,0,0),1,bl(K,12,3,12,ay=1),bl(Q,8,8,8,p=(0,-3,0),ay=1),bl(K,10,2,10,p=(0,-11,0),ay=1),*[espinho(4.6,2.4,(a*3.8,-12.6,b*3.8),tx=K) for a in(-1,1) for b in(-1,1)],bl('b:shroomlight' if 0 else 'b:magenta_concrete',3,4,8.4,p=(0,-6.4,0),luz=1)); poe(t,T)
    s=m('shulker_bullet','shulker/spark',luz=1)
    for x,y,z,e in((-17,-2,-8,1),(17,4,-6,.8),(10,-16,-4,.7)): k=copy.deepcopy(s); k['p']=[x,y,z]; k['s']=V(e); k['r']=[20,30,10]; poe(t,k)
    return t
# ============================================================ CHEFES
def dragao(tx,s=1,luz=0):
    """monta o dragão como o jogo faz: pescoço e cauda são a mesma peça repetida"""
    o=m('ender_dragon',tx,s); nk=copia(o,'neck'); c=g(o,'head'); tira(o,'neck','head'); return o,nk,c
def drag_ori():
    o,nk,c=dragao('enderdragon/dragon',.5)
    for i in range(5): k=copy.deepcopy(nk); k['p']=[0,18-i*1.5,-12-i*10]; poe(o,k)
    c['p']=[0,10,-60]; poe(o,c)
    for i in range(12): k=copy.deepcopy(nk); k['p']=[0,10+i*.8,60+i*10]; poe(o,k)
    for sx,n in((-1,'right'),(1,'left')): mx(o,n+'_wing',r=(-7,sx*14,-sx*14)); mx(o,n+'_wing_tip',r=(0,0,sx*34)); mx(o,n+'_front_leg',r=(60,0,0)); mx(o,n+'_hind_leg',r=(60,0,0))
    return o
@nome('dragao',(drag_ori,),'Ender Dragon (ancião)','chefes')
def _():
    X='enderdragon/dragon'; o,nk,c=dragao(X); A='b:amethyst_block'; EN='b:end_stone'; mx(o,'body',e=(1.35,1.25,1.1)); nk['e']=(1.35,1.35,1.1)
    def cr(p,s): return pc(p,(0,0,0),s,m('end_crystal','end_crystal/end_crystal',1,p=(0,0,0),luz=1)) if 0 else pc(p,(0,0,0),s,pc((0,0,0),(45,30,0),1,bl('b:pink_stained_glass',10,10,10,a=.45),bl('b:magenta_concrete',5.4,5.4,5.4,luz=1)),pc((0,0,0),(20,60,35),1,bl('b:light_blue_stained_glass',13,13,13,a=.3)))
    for i in range(6): a=i/5; k=copy.deepcopy(nk); k['p']=[0,16-a*46-np.sin(a*3.1)*8,-14-i*9.4]; k['r']=[34-i*9,0,0]; poe(o,k,espinho(13,4,(0,k['p'][1]-6,k['p'][2]),(20-i*6,0,0),tx=EN))
    c['p']=[0,-36,-72]; c['r']=[10,0,0]; c['s']=V(1.35); mx(c,'jaw',r=(26,0,0)); poe(c,*[espinho(17,4.4,(sx*6.4,-7,0),(-58,0,sx*26),tx=EN) for sx in(-1,1)],*[espinho(9,3,(sx*8,0,2),(-70,0,sx*60),tx=EN) for sx in(-1,1)],bl('b:magenta_concrete',9,2,13,p=(0,5,-14),luz=1)); poe(o,c); ey=m('ender_dragon','enderdragon/dragon_eyes',luz=1); k=copia(ey,'head'); k['p']=[0,0,0]; k['r']=[0,0,0]; k['e']=(1.01,1.01,1.01); poe(c,k)
    for i in range(13): a=i/12; k=copy.deepcopy(nk); k['e']=tuple(1.3-.7*a for _ in(0,1,2)); k['p']=[np.sin(a*3)*16,14+a*16,64+i*9]; k['r']=[0,np.cos(a*3)*24,0]; poe(o,k)
    for sx,n in((-1,'right'),(1,'left')): mx(o,n+'_wing',r=(-10,sx*16,sx*-30),s=1.25,dp=(sx*4,-6,0)); mx(o,n+'_wing_tip',r=(0,0,sx*42)); mx(o,n+'_front_leg',r=(8,0,-sx*10),e=(1.5,1.1,1.5)); mx(o,n+'_front_leg_tip',r=(-24,0,0),e=(1.4,1,1.4)); mx(o,n+'_front_foot',r=(18,0,0),e=(1.4,1,1.2)); mx(o,n+'_hind_leg',r=(24,0,-sx*6),e=(1.2,1,1.2)); mx(o,n+'_hind_leg_tip',r=(26,0,0)); mx(o,n+'_hind_foot',r=(-50,0,0))
    for x,y,z,l,rz in((-9,-8,0,24,-24),(9,-8,4,22,24),(0,-10,16,30,0),(-8,-8,32,22,-22),(9,-8,40,24,22),(0,-9,54,22,0)): poe(o,espinho(l,8,(x,y+6,z),(-22,0,rz),tx='b:obsidian'),cr((x+np.sin(np.radians(rz))*(l+4),y-l-4,z+l*.42),1.15 if l>25 else .9))
    return o
@nome('warden',('warden','warden/warden'),'Warden','chefes')
def _():
    X='warden/warden'; S='b:sculk'; t=m('warden',X,1.3); b=mx(t,'body',e=(1.25,1.1,1.5),r=(12,0,0)); lu=m('warden','warden/warden_bioluminescent_layer',luz=1); h=mx(b,'head',s=1.15,dp=(0,1,-3),r=(6,0,0)); 
    for n,sx in(('right_tendril',-1),('left_tendril',1)):
        k=copia(h,n); mx(h,n,s=1.7,r=(0,0,sx*-8),dp=(0,4,0)); k['s']=(1.1,1.2,1); k['r']=[0,0,sx*34]; k['p']=[sx*8,-5,2]; poe(h,k)
    for n,sx in(('right_arm',-1),('left_arm',1)): mx(b,n,e=(1.7,1.15,1.7),r=(-22 if sx<0 else -52,0,-sx*8),dp=(sx*2,-1,-1)); poe(g(b,n),bl(S,16,10,16,p=(0,30,0)),bl('b:sculk_catalyst_side',16.4,5,16.4,p=(0,4,0)),*[espinho(7,3,(x,35,-6),(160,0,0)) for x in(-5,0,5)])
    for n in('right_leg','left_leg'): mx(t,n,e=(1.6,1,1.7),dp=(-2 if 'right' in n else 2,0,0))
    for n in('right_ribcage','left_ribcage'): mx(b,n,dp=(0,0,-3),r=(0,30 if 'right' in n else -30,0),s=1.15)
    poe(b,bl('b:sculk_shrieker_can_summon_inner_top' if 0 else S,17,16,3,p=(0,0,-5)),bl('b:cyan_concrete',7,8,2,p=(0,1,-6),luz=1),bl('b:light_blue_concrete',3.6,4.4,2.2,p=(0,1,-6.4),luz=1))
    for i,(x,z,l) in enumerate(((-8,4,12),(8,4,12),(0,6,16),(-4,8,10),(5,8,10))): poe(b,espinho(l,4.4,(x,-12,z),(-34,0,x*3),tx='b:sculk_catalyst_side'),bl('b:light_blue_concrete',1.6,1.6,1.6,p=(x*1.35,-12-l*.76,z+l*.5),luz=1))
    for n in('head',): k=copia(lu,n); k['p']=[0,0,0]; k['r']=[0,0,0]; k['e']=(1.01,1.01,1.01); tira(k,'right_tendril','left_tendril'); poe(h,k)
    return t
@nome('wither',('wither','wither/wither'),'Wither (evolução do Esqueleto Wither)','chefes')
def _():
    X='wither/wither'; t=m('wither',X,2); Y='wither/wither'; K='b:polished_blackstone_bricks'; mx(t,'center_head',s=1.3,p=(0,-3,-2)); mx(t,'right_head',s=1.35,p=(-13,1,-1),r=(0,14,-8)); mx(t,'left_head',s=1.35,p=(15,1,-1),r=(0,-14,8)); mx(t,'shoulders',e=(1.45,1.4,1.6)); mx(t,'ribcage',s=(1.7,1.15,1.7),p=(-2.6,6.9,-1)); tl=g(t,'tail'); T=copia(t,'tail'); mx(t,'tail',e=(1.7,1,1.7),p=(-2.6,18,1),r=(30,0,0))
    T['e']=(1.4,1,1.4); poe(t,pc((-.6,23,4),(0,0,0),1,corrente(T,5,6,(18,0,6),.84,(40,0,0),ponta=(espinho(6,2.4,(1.5,5,1.5),(180,0,0),tx='b:bone_block_side'),))))
    poe(t,pc((.4,12,-2.6),(0,0,0),1,pc((0,0,0),(0,0,45),1,bl('b:diamond_block*ffffff',4.6,4.6,2,luz=1)),pc((0,0,0),(0,0,0),1,bl('b:white_concrete',2.6,2.6,2.6,luz=1),bl('b:light_blue_concrete',8.4,1,1,luz=1),bl('b:light_blue_concrete',1,8.4,1,luz=1))))
    for i,(x,l) in enumerate(((-4,5),(0,7.4),(4,5))): poe(t,espinho(l,2,(x,-8,-2),(-8,0,x*4),tx='b:gold_block'))
    for sx in(-1,1): poe(t,espinho(10,3.4,(sx*9.6,4,3),(-40,0,sx*30),tx=K),espinho(8,3,(sx*5,4,4),(-52,0,sx*12),tx=K),cruz('b:soul_fire_0',6,8,p=(sx*13.6+(0 if sx<0 else 0),-4,0),luz=1))
    for i in range(4): a=i*1.57+.6; poe(t,pc((np.sin(a)*15,20+(i%2)*3,np.cos(a)*11),(0,i*50,0),1,bl('b:soul_sand',3.6,3.6,3.6,r=(20,0,30)),cruz('b:soul_fire_0',4,5,p=(0,-1,0),luz=1)))
    return t
if __name__=='__main__': roda(N,'resto2')
