#!/usr/bin/env python3
"""Próxima leva: Axolote, Morcego, Bacalhau, Zumbi, Creeper, Enderman, Golem de Ferro e Golem de Neve. Uso: v2.py <pasta> [nomes]"""
from desenho import *
N={}; O={}
def nome(k,orig,leg):
    def d(f): N[k]=(f,orig,leg); return f
    return d
# ---- AXOLOTE: coroa de brânquias em leque, crista nas costas, peito erguido
@nome('axolote',('axolotl','axolotl/axolotl_lucy'),'Axolote')
def _():
    t=m('axolotl','axolotl/axolotl_lucy',3.2); b=g(t,'body'); c=g(b,'head')
    mx(t,'body',r=(-10,0,0),dp=(0,-2,0)); mx(t,'head',r=(6,0,0),s=1.35)
    lat,topo=copia(c,'left_gills'),copia(c,'top_gills')
    for sx,n in((-1,'right_gills'),(1,'left_gills')): mx(c,n,r=(0,-sx*18,0),s=(1.7,1.35,1))
    mx(c,'top_gills',s=(1.1,2.1,1))
    for i,(rz,s) in enumerate(((-38,1.9),(38,1.9))): k=copy.deepcopy(topo); k['r']=[0,0,rz]; k['s']=(.75,s,1); k['p']=[(-1 if rz<0 else 1)*2.6,-2.6,-.6]; poe(c,k)
    for i,(rz,s) in enumerate(((-20,1.5),(20,1.5),(0,1.9))): k=copy.deepcopy(topo); k['r']=[-28,0,rz]; k['s']=(.9,s,1); k['p']=[rz/12,-2.8,.6]; poe(c,k)
    mx(b,'tail',r=(10,14,0),s=(1,1.5,1.35))
    for n,rx,rz in(('right_front_leg',10,22),('left_front_leg',10,-22),('right_hind_leg',-10,18),('left_hind_leg',-10,-18)): mx(b,n,r=(rx,0,rz),s=(1.7,1.25,1.7))
    for z in(-7,-4,-1): poe(b,pc((0,-2,z),(-20,0,0),1,fig('axolotl/axolotl_lucy',.1,.1)))
    return t
# ---- MORCEGO: asas de mais de três corpos, orelhas gigantes, presas e garras
@nome('morcego',('bat','bat'),'Morcego')
def _():
    t=m('bat','bat',2.4); c=mx(t,'head',s=1.5,p=(0,1,-1.5)); mx(c,'right_ear',s=(1.5,2.0,1.2),p=(1.6,2.6,0),r=(0,8,-14)); mx(c,'left_ear',s=(1.5,2.0,1.2),p=(-1.6,2.6,0),r=(0,-8,14))
    mx(t,'body',e=(1.5,1.1,1.5)); b=g(t,'body')
    for sx,a,w in((-1,'right_wing','right_wing_tip'),(1,'left_wing','left_wing_tip')):
        mx(b,a,s=(2.1,1.9,1),r=(0,sx*14,-sx*14),dp=(-sx*2.6,-1,1)); mx(b,w,r=(0,sx*26,sx*24),s=(1.35,1.1,1))
        poe(b,pc((sx*3,16.5,-1),(20,0,sx*8),1,bl('b:brown_wool*8a7a66',2.6,6,2.6,ay=0),*[espinho(2.6,.9,(x,5.5,-1),(-200,0,0)) for x in(-.9,.0,.9)]))
    for x in(-1.5,1.5): poe(c,dente(2.6,.8,(x,2.4,-3.2),(-6,0,0)))
    return t
# ---- BACALHAU: barrigudo, bocarra com dentes, em pé sobre o rabo e as nadadeiras
@nome('bacalhau',('cod','fish/cod'),'Bacalhau')
def _():
    X='fish/cod'; t=m('cod',X,4.6); 
    mx(t,'body',e=(2.1,1.75,1.1),p=(0,20.5,0)); mx(t,'tail_fin',s=(1,2.6,2.2),p=(0,19.5,7.4),r=(0,16,0)); mx(t,'top_fin',s=(1,2.6,1.3),p=(0,17.6,0))
    mx(t,'left_fin',s=(3.6,1,2.4),r=(0,-10,38),p=(1.7,22.4,-1)); mx(t,'right_fin',s=(3.6,1,2.4),r=(0,10,-38),p=(-1.7,22.4,-1))
    k=mx(t,'head',e=(2.3,1.35,1.5),p=(0,19.2,0)); mx(t,'nose',e=(2.3,1.2,1.6),p=(0,18.9,-4.3),r=(-10,0,0))
    q=pc((0,23.2,-.6),(24,0,0),1,bl('b:stripped_birch_log*d8c09c',4.7,1.3,6.4,p=(0,0,-3.1)),bl('b:nether_wart_block',3.7,.3,5.2,p=(0,-.75,-3.1)))
    for x in(-2,-1.2,-.4,.4,1.2,2): poe(q,espinho(1.1,.42,(x,-.5,-6)))
    for z in(-4.6,-3,-1.4):
        for sx in(-1,1): poe(q,espinho(1,.42,(sx*2.1,-.5,z)))
    poe(t,q,bl('b:nether_wart_block',4.2,2.6,1,p=(0,21.6,-1.2)))
    for x in(-1.8,-1.1,-.4,.4,1.1,1.8): poe(t,dente(1.2,.42,(x,20.2,-5.4)))
    for i in range(5): poe(t,pc((0,17.6-.1*i,2.2+i*1.1),(-30,0,0),1,bl('b:stripped_oak_log',.4,1.9-.25*i,.7,ay=1)))
    return t
# ---- ZUMBI: corcunda, um braço enorme de punho no chão, cabeça baixa
@nome('zumbi',('zombie','zombie/zombie'),'Zumbi')
def _():
    X='zombie/zombie'; t=m('zombie',X,1.75); tira(t,'hat')
    mx(t,'body',e=(1.75,1.05,2.3),p=(0,-5,-3),r=(24,0,0)); c=mx(t,'head',p=(0,-3.4,-9),s=1.02,r=(8,-6,0))
    cor=corta(copia(t,'right_arm'),.5); cor['e']=(3.1,.62,2.5); cor['p']=[3.6,-8.4,.6]; cor['r']=[34,0,6]; poe(t,cor)
    B=copia(t,'right_arm')
    a=mx(t,'right_arm',p=(-9,-4,-4),r=(-24,0,14),e=(2.2,1.0,2.2)); ante=corta(copy.deepcopy(B),.45); ante['p']=[-1.6,11,0]; ante['r']=[-14,0,-14]; ante['e']=(3,1.15,3); poe(a,ante)
    for i in range(3): poe(ante,espinho(3.2,1.7,(-6.5+i*3.2,11,-5),(-105,0,0)))
    mx(t,'left_arm',p=(8,-2,-4),r=(-42,0,-8),e=(.95,1.05,.95))
    mx(t,'right_leg',p=(-3.6,7.2,1),r=(-8,6,4),e=(1.5,1.4,1.5)); mx(t,'left_leg',p=(3.4,7.2,1),r=(12,-6,-4),e=(1.5,1.4,1.5))
    for i,(y,z,l) in enumerate(((-9.6,-3.4,3.4),(-8.6,.4,4),(-6.4,3.6,3.2))): poe(t,espinho(l,1.5,(.6,y,z),(-28-22*i,0,4)))
    for x in(-2,-.7,.7,2): poe(c,dente(1.2,.6,(x,-1.3,-4.1)))
    return t
# ---- CREEPER: quadrúpede inchado, pele rachada com luz por dentro
@nome('creeper',('creeper','creeper/creeper'),'Creeper')
def _():
    X='creeper/creeper'; L='b:verdant_froglight_side*b4f07c'; t=m('creeper',X,1.5); P0=copia(t,'body'); tira(t,'body')
    c=mx(t,'head',p=(0,2,-13),s=1.35,r=(6,0,0))
    def saco(p,e,r=(0,0,0)): k=copy.deepcopy(P0); k['p']=list(p); k['e']=e; k['r']=list(r); return k
    nuc=pc((0,4,0),(0,0,0),1,bl(L,15,13,21,luz=1)); poe(t,nuc)
    # placas de pele com frestas por onde sai a luz
    for i,(x,y,z,rx,rz,e) in enumerate(((-4.2,-5.6,-7,0,-8,(.98,.72,2)),(4.6,-6.4,-6.6,4,7,(1,.78,2)),(-4.6,-6.4,2.4,-4,-9,(1,.8,2)),(4.4,-5.4,3,-3,9,(1,.72,2)),(-4,-4.4,9.6,-8,-6,(.95,.66,1.3)),(4.3,-4.8,10,-10,6,(.95,.7,1.3)))): poe(t,saco((x,y,z),e,(rx,0,rz)))
    for sx in(-1,1):
        for z,h in((-6.6,.72),(1.4,.8),(8.6,.62)): poe(t,saco((sx*7.2,-3+(1-h)*4,z),(.55,h*1.15,1.75),(0,0,-sx*5)))
    for n,x,z,rx,rz in(('right_front_leg',-7,-9,-6,10),('left_front_leg',7,-9,-6,-10),('right_hind_leg',-7,10,8,10),('left_hind_leg',7,10,8,-10)): mx(t,n,p=(x,9,z),e=(1.9,2.45,1.9),r=(rx,0,rz)); poe(g(t,n),bl(L,8.1,.8,8.1,p=(0,5,0),luz=1),bl(L,8.1,.8,8.1,p=(0,9.5,0),luz=1))
    for x,y,w,h,r in((-2.6,-6.9,.6,3.6,24),(-1.8,-4.4,.6,2.6,-30),(3,-7.2,.6,2.8,-24),(2.6,-1.2,.5,2.2,18)): poe(c,pc((x,y,-4.05),(0,0,r),1,bl(L,w,h,.2,luz=1)))
    return t
# ---- ENDERMAN: altíssimo, mandíbula rasgada, garras compridas e cristais do End
@nome('enderman',('enderman','enderman/enderman'),'Enderman')
def _():
    X='enderman/enderman'; t=m('enderman',X,1.45); O0='enderman/enderman_eyes'
    mx(t,'body',e=(1.35,1.15,1.6),p=(0,-22,-1),r=(14,0,0)); c=mx(t,'head',p=(0,-22,-3),s=1.18,r=(4,0,0)); h=mx(t,'hat',p=(0,-14.4,-3.6),s=(1.18,1.25,1.18),r=(20,0,0))
    poe(t,bl('b:crying_obsidian',6.6,5,6,p=(0,-20.4,-3.2)),bl('b:purple_concrete',6.2,5.6,.4,p=(0,-20,-6.4),luz=1))
    for i,x in enumerate((-3.6,-2.2,-.8,.8,2.2,3.6)): poe(t,dente(2.4+(i%2),.8,(x,-22,-7.4),tx='b:end_stone')); poe(t,espinho(2+(1-i%2)*.8,.8,(x,-15.6,-8),(10,0,0),tx='b:end_stone'))
    for sx,n in((-1,'right_arm'),(1,'left_arm')):
        a=mx(t,n,p=(sx*7,-20,-1),r=(-10 if sx<0 else -52,0,sx*-9 if sx<0 else 4),e=(1.6,.75,1.6)); k=copy.deepcopy(a); k['p']=[0,20,0]; k['r']=[-26,0,sx*4]; k['e']=(1.35,.75,1.35); k['f']={}; poe(a,k)
        for x in(-1.3,0,1.3): poe(k,espinho(6,1,(x,20,-.4),(176,0,x*8),tx='b:amethyst_block',luz=1))
        poe(a,*[espinho(4,1.5,(sx*1,y,1),(-60,0,sx*30),tx='b:amethyst_block',luz=1) for y in(0,4.5)])
    mx(t,'right_leg',p=(-2.6,-8.6,2),r=(-6,0,3),e=(1.4,1.1,1.4)); mx(t,'left_leg',p=(2.6,-8.6,2),r=(8,0,-3),e=(1.4,1.1,1.4))
    for i,(y,z,l) in enumerate(((-23,3,7),(-19,4.4,8),(-14.6,5,6))): poe(t,espinho(l,2,((-1)**i*1.2,y,z),(-52-6*i,0,(-1)**i*14),tx='b:amethyst_block',luz=1))
    poe(t,pc((9.6,-5,-25),(10,30,14),1,bl('b:grass_block_side*ffffff',9,9,9),bl('b:grass_block_top*7fb24a',9.1,.4,9.1,p=(0,-4.5,0))))
    return t
# ---- GOLEM DE FERRO: ombros de bloco de ferro, punho gigante, vinhas e flores
@nome('golem_ferro',('iron_golem','iron_golem/iron_golem'),'Golem de Ferro')
def _():
    X='iron_golem/iron_golem'; t=m('iron_golem',X,1.5); mx(t,'body',e=(1.3,1.1,1.45),p=(0,-9,0)); mx(t,'head',p=(0,-7.6,-5.4),s=1.12,r=(6,0,0))
    a=mx(t,'right_arm',p=(3.4,-11,-1),r=(-12,0,9),e=(1.6,.68,1.6)); k=copy.deepcopy(a); k['p']=[2.6,14,0]; k['r']=[-18,0,-9]; k['e']=(1.95,.55,2.1); k['f']={}; poe(a,k)
    poe(k,bl('b:iron_block',13,11,14,p=(-21.4,16,0)),*[bl('b:iron_block*d8d8d8',2.9,6,4,p=(-26.1+i*3.15,18.4,-7.6)) for i in range(4)])
    b=mx(t,'left_arm',p=(-2.6,-10,0),r=(8,0,-9),e=(1.5,1.02,1.5))
    for sx in(-1,1): poe(t,pc((sx*16,-13,0),(0,0,sx*12),1,bl('b:iron_block',13 if sx<0 else 11,8,14),bl('b:moss_block',11 if sx<0 else 9,1.4,11,p=(0,-4.4,0)),cruz('b:poppy',8,p=(-2,-4.8,-2)),cruz('b:dandelion' if sx>0 else 'b:oxeye_daisy',7.5,p=(3,-4.8,3)),fig('b:vine*5f9a35',11,15,p=(0,-4,-7.3),ay=0),fig('b:vine*5f9a35',11,13,p=(sx*6.8,-4,0),r=(0,90,0),ay=0)))
    poe(t,fig('b:vine*5f9a35',9,14,p=(4,-9,-9.9),ay=0),cruz('b:poppy',7,p=(0,-19.4,-5)))
    for n,x in(('right_leg',-5.6),('left_leg',6)): mx(t,n,p=(x,10,1),e=(1.4,.88,1.6))
    poe(t,bl('b:moss_block',15,1.6,9,p=(0,-11.6,2)))
    return t
# ---- GOLEM DE NEVE: corpo de avalanche, abóbora rachada acesa, espinhos de gelo
@nome('golem_neve',('snow_golem','snow_golem'),'Golem de Neve')
def _():
    X='snow_golem'; t=m('snow_golem',X,1.7); mx(t,'lower_body',e=(1.9,1.3,1.9)); mx(t,'upper_body',p=(0,8.2,0),e=(1.75,1.25,1.7),r=(6,0,0)); c=mx(t,'head',p=(0,-4,-3),s=1.1,r=(6,0,-5))
    tira(t,'left_arm','right_arm')
    ab=pc((0,-4,0),(0,0,0),1,bl('b:pumpkin_side',10.6,9.6,10.4),bl('b:pumpkin_top',10.7,.4,10.5,p=(0,-4.8,0)),pc((0,0,-5.3),(0,0,0),1,bl('b:carved_pumpkin',10.7,9.7,.1),*[bl('b:shroomlight',w,h,.3,p=(x,y,-.1),r=(0,0,r),luz=1) for x,y,w,h,r in((-2.6,-1.3,2.4,1.5,20),(2.6,-1.3,2.4,1.5,-20),(-3,2.2,1.4,1.6,0),(-1,2.7,1.4,1.4,0),(1,2.2,1.4,1.6,0),(3,2.7,1.4,1.4,0),(3.6,-3.6,.5,2.6,30),(4.4,-2,.5,2,-26))]),bl('b:pumpkin_stem*7a9a45',2,3,2,p=(1,-6,0),r=(0,0,14))); c['q']=[]; poe(c,ab)
    for sx in(-1,1):
        br=pc((sx*8.5,2,-1),(-28 if sx<0 else -8,0,-sx*46),1,bl('b:spruce_log',3.4,15,3.4,ay=0),pc((0,14,0),(-24,0,sx*16),1,bl('b:spruce_log',2.8,11,2.8,ay=0),*[bl('b:stripped_spruce_log',1,5.5,1,p=(x,10.4,0),r=(0,0,-x*16),ay=0) for x in(-1.4,0,1.4)])); poe(t,br)
        if sx<0: poe(br,bl('b:snow',10,10,10,p=(3,29,-8),r=(20,30,10)))
    for i,(x,y,z,l,rx,rz) in enumerate(((-6,-1,3,10,-24,-20),(0,-2.4,5,13,-30,0),(6,-1,3,10,-24,20),(-8,8,6,8,-50,-34),(8,8,6,8,-50,34),(0,7,8.6,9,-62,0))): poe(t,espinho(l,3,(x,y,z),(rx,0,rz),tx='b:packed_ice'))
    for i in range(3): poe(t,bl('b:coal_block',1.9,p=(0,2.6+i*4.6,-9.2-.3*i)))
    for a in range(8): poe(t,bl('b:snow',7,4,7,p=(np.sin(a*.785)*12,23,np.cos(a*.785)*12),r=(0,a*31,0)))
    return t
if __name__=='__main__':
    sai=sys.argv[1]; os.makedirs(sai,exist_ok=True); so=sys.argv[2:]
    for k,(f,o,l) in N.items():
        if not so or k in so: linha(m(*o),f(),k,sai); print(k)
    if not so: ks=list(N); [folha(sai,f'folha{i//4+1}.png',[(f'{sai}/{k}.png',N[k][2]) for k in ks[i:i+4]]) for i in range(0,len(ks),4)]
