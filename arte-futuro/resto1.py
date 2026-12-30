#!/usr/bin/env python3
"""Água, mortos-vivos, clássicos que faltavam e os três do Nether sem aprovação. Uso: resto1.py <pasta> [nomes]"""
from desenho import *
N={}
def nome(k,orig,leg,grupo):
    def d(f): N[k]=(f,orig,leg,grupo); return f
    return d
def corrente(base,n,comp,ang,af=.86,r0=(0,0,0),p=(0,0,0),ponta=()):
    """a mesma peça repetida, cada uma presa na ponta da anterior: tentáculo, cauda, minhoca"""
    raiz=None; ult=None
    for i in range(n):
        k=copy.deepcopy(base); k['p']=[0,comp,0] if i else list(p); k['r']=list(ang) if i else list(r0); k['s']=(af,1,af) if i else (1,1,1)
        if ult is None: raiz=k
        else: poe(ult,k)
        ult=k
    poe(ult,*ponta); return raiz
def anel(n,r,f): return [f(np.sin(a)*r,np.cos(a)*r,np.degrees(a)) for i in range(n) for a in[2*np.pi*i/n]]
PR,PE,LM='b:prismarine_bricks','b:dark_prismarine','b:sea_lantern'
# ============================================================ ÁGUA
@nome('golfinho',('dolphin','dolphin'),'Golfinho','agua')
def _():
    t=m('dolphin','dolphin',2.4); b=mx(t,'body',r=(-16,0,0)); c=mx(b,'head',s=(1.15,1.1,1.1)); mx(c,'nose',e=(1.3,1,1.4))
    for n in('left_fin','right_fin'): mx(b,n,s=(1.2,2.3,1.6))
    mx(b,'back_fin',s=(1.4,2.4,1.5),dp=(0,-1,-3)); q=mx(b,'tail',r=(18,0,0)); mx(q,'tail_fin',s=(2.1,1.2,1.7),r=(14,0,0))
    poe(c,pc((0,-2,-4),(76,0,0),1,*[bl(PR if i%2 else LM,2.6-i*.36,3.4,2.6-i*.36,p=(0,-i*3.2,0),r=(0,i*24,0),ay=1,luz=0 if i%2 else 1) for i in range(6)]))
    for z in(1,4,7,10): poe(b,pc((0,-7.1,z),(-24,0,0),1,bl(PE,2.6,1.4+z*.12,2.6,ay=1)))
    return t
def guard(tx,s,k,olho):
    t=m('guardian',tx,s); h=g(t,'head')
    for i in range(12): mx(h,'spike%d'%i,e=(1.25,k,1.25))
    tira(h,'eye'); iris='b:redstone_block' if tx=='guardian' else 'b:purple_concrete'
    poe(h,bl('b:quartz_block_side',2.6*olho,1.7*olho,.6,p=(0,16,-8.2)),bl(iris,1.5*olho,1.5*olho,.6,p=(0,16,-8.5),luz=1),bl('b:black_concrete',.6*olho,1*olho,.6,p=(0,16,-8.8)),bl('b:white_concrete',.35*olho,.35*olho,.6,p=(.4*olho,16-.4*olho,-8.9),luz=1)); return t,h
@nome('guardiao',('guardian','guardian'),'Guardião','agua')
def _():
    t,h=guard('guardian',2.2,2.3,3); mx(h,'tail1',r=(0,24,0))
    for sx in(-1,1): poe(h,bl(PE,1.6,13,9,p=(sx*8.6,16,1)),bl(LM,.8,3,3,p=(sx*9.5,16,1),luz=1))
    for x in(-4,-2,0,2,4): poe(h,espinho(3,1.2,(x,20.4,-8),(150,0,0)))
    return t
@nome('guardiao_anciao',('guardian','guardian_elder'),'Guardião Ancião','agua')
def _():
    t,h=guard('guardian_elder',2.6,1.9,4); pass
    for sx in(-1,1):
        for sz in(-1,1): poe(h,pc((sx*7,8,sz*7),(0,0,0),1,bl(PR,5,9,5,ay=1),bl(PE,6.4,2,6.4,p=(0,-9,0),ay=1),*[bl(PE,1.8,2.2,1.8,p=(a*2.3,-11,b*2.3),ay=1) for a in(-1,1) for b in(-1,1)],bl(LM,2.4,3,2.4,p=(0,-10.8,0),ay=1,luz=1)))
    poe(h,pc((0,8,0),(0,0,0),1,bl(PR,11,5,11,ay=1),bl(PR,7,8,7,p=(0,-5,0),ay=1),bl(PE,8.6,2,8.6,p=(0,-13,0),ay=1),*[bl(PE,2,2.6,2,p=(a*3.2,-15,b*3.2),ay=1) for a in(-1,1) for b in(-1,1)],bl(LM,4,5,4,p=(0,-14.6,0),ay=1,luz=1),*[bl(LM,1.8,2.6,.4,p=(0,-8,z),luz=1) for z in(-3.6,3.6)]))
    for sx in(-1,1): poe(h,fig('b:kelp_plant',7,16,p=(sx*8.8,12,3),r=(0,90,0),ay=0))
    return t
@nome('afogado',('drowned','zombie/drowned'),'Afogado','agua')
def _():
    X='zombie/drowned'; t=m('drowned',X,1.8); tira(t,'hat'); mx(t,'body',e=(1.7,1.05,2),p=(0,-4,-2),r=(16,0,0)); c=mx(t,'head',p=(0,-3.6,-6),r=(6,8,0),s=1.05)
    mx(t,'right_arm',p=(-8.4,-2.6,-3),r=(-62,-10,0),e=(1.5,1.1,1.5)); mx(t,'left_arm',p=(8.4,-2.6,-3),r=(-12,0,-12),e=(1.9,1.35,1.9))
    mx(t,'right_leg',p=(-3.2,8.4,1),r=(-8,0,4),e=(1.5,1.3,1.5)); mx(t,'left_leg',p=(3.2,8.4,1),r=(10,0,-4),e=(1.5,1.3,1.5))
    tr=pc((-10,1.4,-14),(16,0,6),1,bl(PR,1.7,40,1.7,p=(0,2,0)),bl(PE,11,2,2.2,p=(0,-18,0)),*[espinho(11 if x==0 else 8.6,2,(x,-18,0),tx=LM,luz=1) for x in(-4.6,0,4.6)]); poe(t,tr)
    for tx,x,y,z,w,rx,rz in(('b:tube_coral_fan',5,-7,3,13,-30,24),('b:fire_coral_fan',-5,-7,3,13,-30,-24),('b:brain_coral_fan',0,-6,5,12,-60,0)): poe(t,cruz(tx,w,p=(x,y,z),r=(rx,0,rz)))
    poe(t,bl('b:tube_coral_block',7,5,7,p=(6.6,-5,1),r=(0,20,12)),bl('b:fire_coral_block',5,4,5,p=(-6.6,-5.6,2),r=(0,10,-14)),bl('b:horn_coral_block',5,6,4,p=(10,5,-3)),cruz('b:horn_coral',9,p=(8,-8,1),r=(0,0,20)))
    poe(c,fig('b:kelp_plant',8,13,p=(-3.4,-6,-4.3),ay=0),bl('b:brain_coral_block',4.4,3,4.4,p=(2,-9,1))); return t
@nome('lula_brilhante',('squid','squid/glow_squid'),'Lula Brilhante','agua')
def _():
    X='squid/glow_squid'; t=m('squid',X,2,luz=1); q=copia(t,'tentacle0'); q['luz']=1; mx(t,'body',e=(1.15,1.35,1.15),p=(0,4,0)); tira(t,*['tentacle%d'%i for i in range(8)])
    c=corta(copy.deepcopy(q),0,.5); c['e']=(1.9,.5,1.9)
    for i,k in enumerate(anel(8,5.2,lambda x,z,a:(x,z,a))):
        x,z,a=k; poe(t,pc((x,14,z),(0,a,0),1,corrente(c,5,8.6,(-16 if i%2 else 12,0,8),.84,(38,0,0),ponta=(bl('b:pearlescent_froglight_side',4.2,5,4.2,p=(0,9,0),luz=1),))))
    for sx in(-1,1): poe(t,pc((sx*5.6,-5,0),(0,0,sx*30),1,bl('b:glow_lichen',.1,.1,.1),fig(X,12,12,p=(sx*4,2,0),uv=(12/64,12/32,24/64,28/32),luz=1)))
    for x,y in((-3.6,-2),(3.4,-5),(0,-8)): poe(t,bl('b:pearlescent_froglight_side',2.6,p=(x,y,-6.8),luz=1))
    return t
@nome('baiacu',('pufferfish_big','fish/pufferfish'),'Baiacu','agua')
def _():
    X='fish/pufferfish'; t=m('pufferfish_big',X,3.4); c=[k for k in t['f'] if 'fin' in k and 'blue' not in k]; tira(t,*c)
    for sx,n in((-1,'right_blue_fin'),(1,'left_blue_fin')): mx(t,n,s=(3.6,1.6,3),r=(0,sx*20,sx*16))
    E='b:stripped_oak_log*f0d890'
    for f in range(6):
        R=((0,0,0),(90,0,0),(180,0,0),(-90,0,0),(0,0,90),(0,0,-90))[f]
        for i in(-1,0,1):
            for j in(-1,0,1):
                if f==1 and (i or j) and abs(i)<2 and j<1: continue
                if f==1 and j<1: continue
                poe(t,pc((0,18,0),R,1,espinho(5.2 if not(i or j) else 4,.95,(i*2.8,-4,j*2.8),(-j*24,0,i*24),tx=E)))
    poe(t,bl('b:nether_wart_block',3.4,1.5,.3,p=(0,20.2,-4.1)),*[dente(1.1,.8,(x,19.4,-4.4)) for x in(-.9,0,.9)]); return t
@nome('salmao',('salmon','fish/salmon'),'Salmão','agua')
def _():
    t=m('salmon','fish/salmon',3.6); f=mx(t,'body_front',e=(1.9,1.6,1),p=(0,19,0),r=(-14,0,0)); b=mx(t,'body_back',e=(1.55,1.3,1),p=(0,20.8,7.4),r=(12,18,0)); mx(b,'back_fin',s=(1,2.2,1.8),r=(0,18,0)); mx(b,'top_back_fin',s=(1,1.8,1.4),dp=(0,1,0))
    mx(f,'top_front_fin',s=(1,3.4,2),p=(0,-8,3)); c=mx(t,'head',e=(1.9,1.5,1.6),p=(0,18,.4),r=(-22,0,0))
    for n,sx in(('left_fin',1),('right_fin',-1)): mx(t,n,s=(4,1,3),p=(sx*2.6,21.5,1),r=(0,0,sx*30))
    G='b:stripped_mangrove_log'
    q=pc((0,20.6,-1.4),(16,0,0),1,bl(G,3.2,1.1,5.4,p=(0,0,-2.6)),bl(G,2.4,2.8,1.2,p=(0,-1.4,-5.2),r=(-26,0,0)),*[espinho(1.4,.5,(x,-.4,z)) for x in(-1.2,1.2) for z in(-4,-2.6,-1.2)]); poe(t,q)
    poe(c,pc((0,-.6,-4.6),(30,0,0),1,bl(G,2.6,1.4,2.6),bl('b:bone_block_side',.8,2,.8,p=(0,1.4,-.8)))); return t
@nome('peixe_tropical',('tropical_fish_large','fish/tropical_b*ff8a1c'),'Peixe Tropical','agua')
def _():
    t=m('tropical_fish_large','fish/tropical_b*ff8a1c',4); d=m('tropical_fish_large#pattern','fish/tropical_b_pattern_1*fff4e0',4.02); O=pc(); poe(O,t,d)
    for x,y,z,w,rx,rz,tx in((0,12,-2,13,0,0,'tube'),(0,12,2,15,-20,0,'bubble'),(0,13,6,13,-46,0,'tube')): poe(t,pc((0,y+4,z),(rx,0,0),1,fig(f'b:{tx}_coral_fan',w*.6,w*.6,r=(0,90,0))))
    for sx in(-1,1): poe(t,pc((sx*1.4,20.6,-1),(0,0,sx*72),1,fig('b:bubble_coral_fan',7,8,r=(0,20,0))))
    poe(t,pc((0,20,4),(-90,0,0),1,fig('b:tube_coral_fan',9,8,r=(0,90,0)))); return O
@nome('sapo',('frog','frog/temperate_frog'),'Sapo','agua')
def _():
    X='frog/temperate_frog'; t=m('frog',X,3); r=g(t,'root'); b=mx(r,'body',e=(1.35,1.8,1.15),dp=(0,-1.4,0),r=(-10,0,0)); c=mx(b,'head',e=(1.4,1.35,1.1),dp=(0,-1.7,0),r=(-14,0,0)); mx(c,'eyes',s=1.35,dp=(0,-.1,0))
    mx(b,'croaking_body',s=(1.35,3.4,2),p=(0,-.4,-6.4)); mx(b,'tongue',s=(.9,1,1.6),p=(0,-2,-6),r=(6,0,0)); poe(c,bl('b:nether_wart_block',8,1.5,7,p=(0,1.4,-3.2)))
    for sx,n in((-1,'right_arm'),(1,'left_arm')): mx(b,n,e=(1.6,1.7,1.4),dp=(sx*1,.2,0),r=(10,0,-sx*12)); mx(g(b,n),('right' if sx<0 else 'left')+'_hand',s=1.3,dp=(0,1.4,0))
    for sx,n in((-1,'right_leg'),(1,'left_leg')): mx(r,n,s=1.7,dp=(sx*2,-1.6,1)) 
    for x,y,z,l in((-2.5,-5,-1,2.2),(2.2,-5.2,1.4,2.6),(0,-5.3,-3,1.8),(-1,-5,3,2)): poe(b,bl('b:moss_block',l,1.4,l,p=(x,y+.6,z-3),r=(0,l*20,0)))
    None; return t
@nome('girino',('tadpole','tadpole/tadpole'),'Girino','agua')
def _():
    X='tadpole/tadpole'; t=m('tadpole',X,6); mx(t,'body',e=(1.8,2,1.6),p=(0,21,-3)); mx(t,'tail',s=(1,2.4,1.8),p=(0,21,1.4),r=(0,16,0))
    F='frog/temperate_frog'; s=m('frog',F)
    for sx,n in((-1,'right_leg'),(1,'left_leg')): k=copia(s,n); k['p']=[sx*2,22.2,0]; k['s']=(.55,.6,.55); poe(t,k)
    for sx in(-1,1): poe(t,bl('b:white_concrete',.5,.5,.2,p=(sx*1.5,19.7,-3.1),luz=1))
    poe(t,bl('b:nether_wart_block',3,.7,.2,p=(0,22,-3.1)),*[dente(.5,.4,(x,21.7,-3.3)) for x in(-1,-.3,.4,1.1)]); return t
# ============================================================ MORTOS-VIVOS E CLÁSSICOS
@nome('esqueleto',('skeleton','skeleton/skeleton'),'Esqueleto','mortos')
def _():
    X='skeleton/skeleton'; B='b:bone_block_side'; t=m('skeleton',X,2); tira(t,'hat'); mx(t,'body',e=(1.35,1.1,1.5),p=(0,-4,-1),r=(8,0,0)); c=mx(t,'head',p=(0,-4.4,-3),s=1.1,r=(4,-10,0))
    mx(t,'right_leg',p=(-2.6,8.6,0),r=(-6,0,4),e=(1.7,1.28,1.7)); mx(t,'left_leg',p=(2.6,8.6,0),r=(8,0,-4),e=(1.7,1.28,1.7))
    mx(t,'left_arm',p=(7,-2,-1),r=(-84,-14,0),e=(1.5,1.1,1.5)); mx(t,'right_arm',p=(-7,-2,-1),r=(-72,34,0),e=(1.5,1.05,1.5))
    ar=pc((4.6,-1.6,-14),(0,0,0),1.1)      # arco feito de costelas
    for sy in(-1,1): k=pc((0,0,0),(sy*16,0,0),1,bl(B,1.7,9,2.2,ay=.5+.5*-sy)); k2=pc((0,sy*8.6,0),(sy*24,0,0),1,bl(B,1.4,8,1.7,ay=.5+.5*-sy)); poe(k2,espinho(4,1.2,(0,sy*7,0),(180 if sy>0 else 0,0,0))); poe(k,k2,pc((0,sy*4,-1),(sy*70,0,0),1,bl(B,1,4,1,ay=.5+.5*-sy))); poe(ar,k)
    poe(ar,bl('b:white_wool',.3,30,.3,p=(0,0,8.6)),pc((0,0,2),(90,0,0),1,bl(B,.9,20,.9),espinho(4,1.8,(0,8.4,0),(180,0,0)))); poe(t,ar)
    for i in range(4):
        for sx in(-1,1): poe(t,pc((sx*3.6,-1.6+i*2.7,-2.6),(0,sx*-30,sx*(62-6*i)),1,bl(B,1.2,6.5-i*.7,1.2,ay=1)))
    for x,z in((-5.6,1),(5.6,1)): poe(t,espinho(6,2.4,(x,-5,z),(0,0,np.sign(x)*34)))
    return t
@nome('aldeao_zumbi',('zombie_villager','zombie_villager/zombie_villager'),'Aldeão Zumbi','mortos')
def _():
    X='zombie_villager/zombie_villager'; t=m('zombie_villager',X,1.9); tira(t,'hat_rim'); mx(t,'body',e=(1.7,1.05,2.1),p=(0,-3,-2),r=(16,0,0)); c=mx(t,'head',p=(0,-2,-6.6),s=1.2,r=(6,0,7))
    mx(t,'right_arm',p=(-8,-1.4,-3),r=(-96,-14,0),e=(1.7,1.2,1.7)); mx(t,'left_arm',p=(8,-1.4,-3),r=(-34,0,-6),e=(1.5,1.35,1.5)); mx(t,'right_leg',p=(-3,9,1),e=(1.4,1.25,1.4),r=(-8,0,4)); mx(t,'left_leg',p=(3,9,1),e=(1.4,1.25,1.4),r=(8,0,-4))
    poe(t,pc((-9.6,-1,-18),(8,0,-10),1,bl('b:spruce_log',2,27,2,p=(0,3,0)),pc((0,-9,0),(0,0,0),1,bl('b:bell_side' if False else 'b:gold_block',8.4,8,8.4,p=(0,0,0)),bl('b:gold_block',10.6,2,10.6,p=(0,4.6,0)),bl('b:dark_oak_planks',11,2.4,3,p=(0,-5,0)))))
    poe(t,bl('b:barrel_side',10,11,8,p=(0,0,6.4),r=(16,0,0)),bl('b:barrel_top',10,.4,8,p=(0,-5.4,4.8),r=(16,0,0)),*[cruz('b:wheat_stage7',9,p=(x,-5,5),r=(-10,0,x*5)) for x in(-3,0,3)]); return t
@nome('porco_aranha',('pig','pig/pig'),'Porco-Aranha (nosso)','mortos')
def _():
    t=m('pig','pig/pig',1.9); mx(t,'body',e=(1.1,1,1.15),dp=(0,-3,0)); c=mx(t,'head',s=1.25,dp=(0,-2,-2),r=(6,0,0)); tira(t,'right_front_leg','left_front_leg','right_hind_leg','left_hind_leg'); s=m('spider','spider/spider')
    for i,z in enumerate((-6,-2,2,6)):
        for sx in(-1,1):
            k=corta(copia(s,'left_front_leg' if sx>0 else 'right_front_leg'),0); k['p']=[sx*4.6,13,z]; k['r']=[0,sx*(24-16*i),-sx*28]; k['e']=(.75,1.2,1.2); q=copy.deepcopy(k); q['p']=[sx*10.6,0,0]; q['r']=[0,0,sx*96]; q['e']=(.8,1,1); poe(k,q); poe(t,k)
    for x,y,l in((-2.2,-3.4,1.3),(2.2,-3.4,1.3),(-.8,-3.6,1),(.8,-3.6,1)): poe(c,bl('b:redstone_block',l,l,.4,p=(x,y,-8.1),luz=1))
    for sx in(-1,1): poe(c,espinho(4,1.4,(sx*2.6,2.6,-8),(196,0,sx*8)))
    a=copia(s,'body1'); a['p']=[0,8,13]; a['e']=(1,1,.9); a['r']=[16,0,0]; poe(t,a); return t
@nome('husk',('husk','zombie/husk'),'Husk','mortos')
def _():
    X='zombie/husk'; S='b:cut_sandstone'; t=m('husk',X,1.8); tira(t,'hat'); mx(t,'body',e=(1.6,1.1,1.8),p=(0,-4.6,-1),r=(8,0,0)); c=mx(t,'head',p=(0,-4.8,-3.4),r=(4,-6,0),s=1.08)
    mx(t,'right_arm',p=(-8,-3,-1),r=(-26,0,12),e=(1.5,1.15,1.5)); mx(t,'left_arm',p=(8,-3,-1),r=(-74,10,0),e=(1.4,1.25,1.4)); mx(t,'right_leg',p=(-3,8.8,0),e=(1.5,1.27,1.5),r=(-6,0,4)); mx(t,'left_leg',p=(3,8.8,0),e=(1.5,1.27,1.5),r=(8,0,-4))
    poe(g(t,'right_arm'),bl('b:chiseled_sandstone',10,9,10,p=(-1.5,14,0)),*[espinho(3,2,(-1.5+a*5,14,b*5),(b*90,0,a*90),tx=S) for a,b in((0,-1),(-1,0),(0,1))])
    poe(c,bl('b:gold_block',9.2,2.2,9.2,p=(0,-6.6,0)),bl('b:lapis_block',1.8,2,.6,p=(0,-6.6,-4.8)),*[bl('b:gold_block' if i%2 else 'b:lapis_block',2,9,7.6,p=(sx*(5.2),-3.4+0,1.4-0)) for i,sx in enumerate((-1,1))],espinho(4,1.6,(0,-7,-4.6),(20,0,0),tx='b:gold_block'))
    for i in range(4): poe(t,bl(S,13.4-i,1.5,8,p=(0,-2.6+i*3,-.6+i*.3),r=(8,0,(-1)**i*9)))
    poe(t,bl('b:sandstone_top',9,4,8,p=(8,-6.6,0),r=(0,0,12)),bl('b:sandstone_top',9,4,8,p=(-8,-6.6,0),r=(0,0,-12)),*anel(7,8,lambda x,z,a: bl('b:sand',7,2.2,7,p=(x,23.2,z),r=(0,a+20,0)))); return t
@nome('stray',('stray','skeleton/stray'),'Stray','mortos')
def _():
    X='skeleton/stray'; I='b:packed_ice'; t=m('stray',X,1.95); ov=m('stray#outer','skeleton/stray_overlay'); tira(t,'hat'); mx(t,'body',e=(1.4,1.1,1.6),p=(0,-4,0)); c=mx(t,'head',p=(0,-4.2,-2),s=1.1,r=(6,8,0))
    for n in('head','body'): k=copia(ov,n); k['p']=[0,0,0]; k['e']=(1.04,1.03,1.05); poe(g(t,n),k) if n=='head' else None
    k=copia(ov,'body'); k['p']=[0,-4.2,0]; k['e']=(1.5,1.25,1.8); poe(t,k)
    mx(t,'right_leg',p=(-2.6,8.6,0),e=(1.7,1.28,1.7),r=(-6,0,4)); mx(t,'left_leg',p=(2.6,8.6,0),e=(1.7,1.28,1.7),r=(6,0,-4)); mx(t,'left_arm',p=(7,-2,0),r=(-86,-10,0),e=(1.5,1.1,1.5)); mx(t,'right_arm',p=(-7,-2,0),r=(-20,0,10),e=(1.5,1.3,1.5))
    ar=pc((5.4,-2,-14))
    for sy in(-1,1): k=pc((0,0,0),(sy*18,0,0),1,bl(I,1.9,10,2.4,ay=.5+.5*-sy)); k2=pc((0,sy*9,0),(sy*30,0,0),1,bl('b:blue_ice',1.5,8,1.9,ay=.5+.5*-sy)); poe(k2,espinho(5,1.4,(0,sy*7,0),(180 if sy>0 else 0,0,0),tx=I)); poe(k,k2); poe(ar,k)
    poe(ar,bl('b:white_wool',.3,30,.3,p=(0,0,10))); poe(t,ar)
    for x,y,z,l,rx,rz in((-6,-5,1,9,-10,-34),(6,-5,1,9,-10,34),(-3,-4,4,8,-44,-14),(3,-4,4,8,-44,14)): poe(t,espinho(l,2.6,(x,y,z),(rx,0,rz),tx=I))
    for i in range(5): poe(c,espinho(5-abs(i-2),1.6,(-3.4+i*1.7,-7.6,-1),(-10,0,(i-2)*13),tx='b:blue_ice'))
    return t
@nome('phantom',('phantom','phantom'),'Phantom','mortos')
def _():
    t=m('phantom','phantom',2); t['r']=[42,0,0]; b=mx(t,'body',e=(1.8,1.8,1.3)); c=mx(b,'head',s=(1.6,1.6,1.5),dp=(0,.6,-1))
    for sx,a,w in((-1,'right_wing_base','right_wing_tip'),(1,'left_wing_base','left_wing_tip')): mx(b,a,s=(2.1,1.4,2),r=(0,sx*8,-sx*-10 if 0 else sx*-12),dp=(sx*1,0,0)); mx(b,w,s=(1.5,1,1.1),r=(0,sx*14,sx*24))
    q=mx(b,'tail_base',s=(1.6,1.6,1.9),r=(-8,0,0),dp=(0,0,3)); mx(q,'tail_tip',s=(1.2,1,2.2),r=(10,0,0)); poe(g(q,'tail_tip'),espinho(5,1.4,(0,0,5),(-90,0,0)),espinho(3.4,1,(0,0,4),(-60,0,40)),espinho(3.4,1,(0,0,4),(-60,0,-40)))
    for x in(-2.4,-.8,.8,2.4): poe(c,dente(2,.7,(x-.5,1,-4.8)))
    e=m('phantom','phantom_eyes',luz=1); k=copia(e,'head'); k['p']=[0,0,0]; k['r']=[0,0,0]; k['e']=(1.02,1.02,1.02); poe(c,k)
    for i in range(5): poe(b,espinho(4.6-i*.5,1.3,(-.5,-3,-5+i*2.6),(-40,0,0)))
    return t
def cavalo(tx,s=1.5,k='horse'):
    t=m(k,tx,s); tira(t,*[a+'_baby_leg' for a in('right_hind','left_front','right_front','left_hind')],'saddle','head_saddle','mouth_saddle_wrap','left_saddle_line','right_saddle_line','left_saddle_mouth','right_saddle_mouth'); return t
@nome('cavalo_esqueleto',('horse','horse/horse_skeleton'),'Cavalo Esqueleto','mortos')
def _():
    t=cavalo('horse/horse_skeleton',1.7); B='b:bone_block_side'; mx(t,'body',e=(1.05,1,1)); h=mx(t,'head_parts',r=(18,0,0),s=1.15); tira(h,'mane'); mx(t,'tail',s=0.01)
    for i in range(6): poe(h,cruz('b:soul_fire_0',9-abs(i-2)*.8,11-i*.6,p=(0,-9+i*2.8,4),r=(-46,0,0),luz=1))
    poe(t,*[cruz('b:soul_fire_0',9,13-i*2,p=(0,8+i*4,9+i*4.4),r=(-70-i*20,0,0),luz=1) for i in range(3)])
    for n in('right_front_leg','left_front_leg','right_hind_leg','left_hind_leg'): sx=-1 if 'right' in n else 1; k=mx(t,n,e=(1.1,1,1.1)); poe(k,*[cruz('b:soul_fire_0',6.5,7,p=(sx*-1+0,11,0),luz=1)])
    for i in range(5):
        for sx in(-1,1): poe(t,pc((sx*4.6,3.6,-9+i*4),(0,0,sx*-14),1,bl(B,1.3,8,1.6,ay=0),pc((0,7.6,0),(0,0,sx*50),1,bl(B,1.1,4.6,1.4,ay=0))))
    poe(h,pc((0,-10,-3),(24,0,0),1,espinho(11,2.2,(0,0,0),tx=B))); return t
@nome('cavalo_zumbi',('horse','horse/horse_zombie'),'Cavalo Zumbi','mortos')
def _():
    t=cavalo('horse/horse_zombie',1.75); h=mx(t,'head_parts',r=(52,0,0),s=1.25,dp=(0,1,0)); mx(t,'body',e=(1.3,1.15,1.05)); B='b:bone_block_side'
    for n in('right_front_leg','left_front_leg','right_hind_leg','left_hind_leg'): mx(t,n,e=(1.5,1,1.5),r=(0,0,6 if 'right' in n else -6))
    for i in range(4): poe(t,pc((6.5,4.4,-8+i*3.6),(0,0,-10),1,bl(B,1.2,7.6,1.5,ay=0)))
    poe(t,bl('b:nether_wart_block',.6,8,14,p=(6.4,8.2,-2.6)),bl('b:moss_block',10,1.6,12,p=(-2,1.6,0)),*[cruz('b:brown_mushroom' if i%2 else 'b:red_mushroom',7,p=(-4+i*3,1.4,-6+i*5)) for i in range(3)],fig('b:vine*6f8a45',12,11,p=(-6.8,2,2),r=(0,90,0),ay=0))
    for i in range(5): poe(h,espinho(4.6,1.5,(0,-9+i*3.2,6),(-70,0,0)))
    for x in(-1.4,0,1.4): poe(h,dente(2,.8,(x,-6,-6.6)))
    return t
# ============================================================ NETHER (os três sem aprovação)
@nome('ghast',('ghast','ghast/ghast'),'Ghast','nether')
def _():
    X='ghast/ghast_shooting'; s=MOD['ghast#main']; t=pc((0,0,0),(0,0,0),1); b=m('ghast',X); c=copia(b,'body'); c['p']=[0,0,0]; te=copia(b,'tentacle0')
    cima=corta(copy.deepcopy(c),0,.62); cima['e']=(2,1.24,2); cima['p']=[0,-6,0]; cima['r']=[-7,0,0]; baixo=corta(copy.deepcopy(c),.8,1); baixo['e']=(1.9,.42,1.9); baixo['p']=[0,14,1.5]; baixo['r']=[13,0,0]; W='b:nether_wart_block'
    poe(t,cima,baixo,bl(W,27,9,26,p=(0,8,2)),bl('b:shroomlight',12,4.6,.6,p=(0,9,-11.4),luz=1))
    for i in range(9): x=-13+i*3.25; poe(t,dente(5.4 if i%2 else 3.6,2,(x,3.4,-14.6),tx='b:quartz_block_side')); poe(t,espinho(4.8 if i%2==0 else 3.2,2,(x,12.6,-15.4),(8,0,0),tx='b:quartz_block_side'))
    for sx in(-1,1): poe(cima,*[bl('b:crying_obsidian',2.2,3+i*.4,.4,p=(sx*7.4,2.4+i*2.6,-16.2),luz=1) for i in range(3)])
    q=corta(copy.deepcopy(te),0); q['e']=(2.2,1.1,2.2); h=max(v[1] for _,f in te['q'] for v in f[:,:3])
    for i,(x,z) in enumerate([(a,b) for a in(-9,0,9) for b in(-8,1,10)]): poe(t,pc((x,17,z),(0,0,0),1,corrente(q,3+(i%2),h*1.05,(10 if z>0 else -8,0,-x*1.1),.82,(z*1.4,0,-x*1.6),ponta=())))
    return t
@nome('magma',('magma_cube','slime/magmacube'),'Cubo de Magma','nether')
def _():
    t=m('magma_cube','slime/magmacube',1); ks=[k for k in t['f']]; O=pc((0,0,0),(0,0,0),3.4); L='b:magma'; R='b:blackstone'
    for i in range(8): k=copia(t,'cube%d'%i); k['p']=[(i%3-1)*.45,i*.55-4.4,((i*2)%3-1)*.4]; k['r']=[0,i*5-16,0]; poe(O,k)
    k=copia(t,'inside_cube'); k['e']=(1.6,1.6,1.6); k['p']=[0,-9.4,0]; k['luz']=1; poe(O,k,bl('b:lava_still',7,11,7,p=(0,17.8,0),luz=1))
    for sx in(-1,1): a=pc((sx*4.6,17.4,-.6),(-14,0,-sx*24),1,bl(R,2.4,4.6,2.4,ay=0),pc((0,4.2,0),(-26,0,sx*22),1,bl(L,1.8,1,1.8,ay=0,luz=1),bl(R,4,4,4.2,p=(0,.8,0),ay=0),*[bl(R,1.05,1.6,1.4,p=(-1.35+i*1.35,4.2,-1.8)) for i in range(3)])); poe(O,a)
    for i,(x,z,l) in enumerate(((-2.4,-1,3),(0,.6,4.4),(2.4,-.6,3.4),(-1,2.6,2.8),(1.8,2.4,2.6))): poe(O,espinho(l,1.5,(x,12.6,z),(-z*5,0,x*8),tx='b:basalt_side'))
    poe(O,cruz('b:fire_0',5,7,p=(0,12.6,0),luz=1)); return O
@nome('strider',('strider','strider/strider'),'Strider','nether')
def _():
    X='strider/strider'; t=m('strider',X,1.9); b=mx(t,'body',e=(1.25,1.05,1.25),dp=(0,-6,0),r=(-6,0,0)); L='b:lava_still'
    for n in[k for k in b['f'] if 'bristle' in k]: mx(b,n,s=(1.7,1,1.3))
    for n,sx in(('right_leg',-1),('left_leg',1)): mx(t,n,e=(1.45,1.35,1.45),dp=(sx*2.4,-6,0),r=(0,0,-sx*0)); poe(g(t,n),*[bl(L,6.1,1.1,6.1,p=(0,y,0),luz=1) for y in(6,12)],bl('b:magma',9,3,10,p=(0,22,-1),luz=1),*[espinho(3.4,1.7,(x,22.4,-6),(100,0,0),tx='b:basalt_side') for x in(-3,0,3)])
    y0=min(v[1] for _,f in b['q'] for v in f[:,:3])*1.05
    for i,(x,z,h) in enumerate(((-5,-4,6),(0,-5,9),(5,-4,6),(-4,3,7),(4,3,7),(0,6,8))): poe(b,espinho(h,3.4,(x,y0+.6,z),(-z*4,0,x*5),tx='b:basalt_side'))
    poe(b,bl(L,12,.8,12,p=(0,y0-.2,0),luz=1),*[cruz('b:fire_0',7,9,p=(x,y0,z),luz=1) for x,z in((-3,0),(3.4,1),(0,3))]); 
    for sx in(-1,1): poe(b,espinho(9,3,(sx*8,y0+5,-6),(30,0,sx*58),tx='b:basalt_side'))
    return t
def roda(N,arq):
    sai=sys.argv[1]; os.makedirs(sai,exist_ok=True); so=sys.argv[2:]; E=[]
    for k,(f,o,l,gr) in N.items():
        if so and k not in so and gr not in so: continue
        try: linha(o[0]() if callable(o[0]) else cavalo(o[1],1,o[0]) if o[0] in('horse','donkey','mule') else m(*o),f(),k,sai)
        except Exception as e: import traceback; E.append(f'{k}: {traceback.format_exc().splitlines()[-1]} {[x.strip() for x in traceback.format_exc().splitlines() if "resto" in x][-1:]}')
    print('\n'.join(E) or 'sem erro')
    for gr in dict.fromkeys(v[3] for v in N.values()):
        ks=[k for k in N if N[k][3]==gr and os.path.exists(f'{sai}/{k}.png')]; [folha(sai,f'{gr}{i//4+1}.png',[(f'{sai}/{k}.png',N[k][2]) for k in ks[i:i+4]]) for i in range(0,len(ks),4)]
if __name__=='__main__': roda(N,'resto1')
