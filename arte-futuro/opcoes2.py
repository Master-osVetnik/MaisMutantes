#!/usr/bin/env python3
"""Segunda rodada dos golens (25/12/2026): sem espinhos; neve grandalhão com pernas e braços; ferro robusto com a cabeça do jogo maior. Uso: opcoes2.py <pasta>"""
from desenho import *
import opcoes; from opcoes import abobora,nev_ori,G,S
N={}
def nome(k,orig,leg):
    def d(f): N[k]=(f,orig,leg); return f
    return d
# ================= FERRO: só peças e textura do próprio golem
def ferro(corpo,cab,braco,ante,perna,pc_,postura=0,ry=0):
    """corpo/braco/ante/perna: escala; cab: tamanho da cabeça; postura: inclinação do tronco"""
    t=m('iron_golem',G,1.6); o=m('iron_golem',G); H=24-16*perna[1]; W=9*corpo[0]
    b=mx(t,'body',e=corpo,p=(0,H-15*corpo[1]+1.2,0),r=(postura,0,0)); topo=b['p'][1]-2*corpo[1]; frente=np.sin(np.radians(postura))
    mx(t,'head',s=cab,p=(0,topo+1.6*cab+pc_[0],pc_[1]),r=(4,0,0))
    for sx,n,l in((-1,'right_leg','right_leg'),(1,'left_leg','right_leg')):
        k=copia(o,'right_leg'); k['e']=perna; k['p']=[sx*W*.5+(.5*perna[0]),H,1]; k['r']=[0,0,0]; t['f'][n]=k
    for sx,n in((-1,'right_arm'),(1,'left_arm')):
        k=corta(copia(o,'right_arm'),0,.5); q=copia(o,'right_arm'); la=4*braco[0]
        k['e']=(braco[0],braco[1],braco[2]); d=11*braco[0]; k['p']=[-sx*0+sx*(W+la/2)+d,topo+2.5*braco[1],0]; k['r']=[0,0,0]
        # gira em volta do ombro: peça-mãe no ombro
        om=pc((sx*(W+la/2-.6),topo+2.4,-frente*3),(ry if sx<0 else -ry*.4,0,-sx*5)); k['p']=[d,0,0]; q=corta(q,.42); q['e']=ante; q['p']=[11*ante[0],2.5*ante[1],0]
        poe(om,k,pc((0,27.5*braco[1]-3,0),(-16,0,sx*5),1,q)); t['f'][n]=om
    return t
@nome('ferro_d',('iron_golem',G),'Golem de Ferro D: robusto')
def _(): return ferro((1.6,1.25,1.75),1.5,(1.75,.5,1.7),(2.0,.42,2.0),(1.75,.8,1.9),(0,-6))
@nome('ferro_e',('iron_golem',G),'Golem de Ferro E: mais largo e baixo, pescoço enterrado')
def _(): return ferro((1.85,1.2,2.1),1.65,(2.0,.46,2.0),(2.3,.42,2.3),(2.0,.62,2.1),(4,-9))
@nome('ferro_f',('iron_golem',G),'Golem de Ferro F: curvado, braços compridos')
def _(): return ferro((1.65,1.25,1.8),1.5,(1.8,.55,1.75),(2.3,.5,2.3),(1.75,.72,1.9),(3.4,-13),postura=16,ry=-14)
# ================= NEVE: gente grande de neve, com pernas; gelo só em bloco
W_='b:snow'; IC='b:packed_ice'; BI='b:blue_ice'
def face(o,p,l,e): k=copia(m('snow_golem',S),o); k['p']=list(p); k['e']=e; return k
def neve2(peito,barriga,cab,ombro,braco,mao,perna,gelo=0,post=0,abre=8,ry=(-10,-10)):
    """medidas em pixels: peito/barriga (l,a,p), ombro lado, braco (l,comp), mao lado, perna (l,a)"""
    t=pc((0,0,0),(0,0,0),1.7); H=24-perna[1]
    for sx in(-1,1): poe(t,pc((sx*(barriga[0]/2-perna[0]/2),24,0),(0,0,0),1,bl(W_,perna[0],perna[1]+1,perna[0]+1,ay=1),bl(IC if gelo else W_,perna[0]+1.4,2.6,perna[0]+3.4,p=(0,.02,-.8),ay=1)))
    tr=pc((0,H,0),(post,0,0)); poe(t,tr); b=face('lower_body',(0,0,0),0,(1,1,1)); 
    def tronco(n,dim,y):
        k=copia(m('snow_golem',S),n); v=np.concatenate([q[:,:3] for _,q in k['q']]); mn,mx_=v.min(0),v.max(0); e=[dim[i]/(mx_[i]-mn[i]) for i in range(3)]; k['e']=tuple(e); k['p']=[0,y-mx_[1]*e[1],0]; return k
    poe(tr,tronco('lower_body',barriga,0)); y=-barriga[1]+1; poe(tr,tronco('upper_body',peito,y)); y-=peito[1]
    poe(tr,abobora(cab,(0,y-cab*.5+(3 if post else 1),-(peito[2]*.5-cab*.42) if post else -1.4),(-post+4 if post else 0,0,0)))
    if gelo:
        for x,yy,z,l,r in((-peito[0]*.32,y+.6,peito[2]*.2,6,12),(peito[0]*.3,y+.4,peito[2]*.26,7,-16),(0,y+1,peito[2]*.42,5,6)): poe(tr,bl(IC,l+1,2.4,l,p=(x,yy-.4,z),r=(0,r,0)))
    for i,sx in enumerate((-1,1)):
        a=pc((sx*(peito[0]/2+braco[0]*.36),y+ombro*.42,0),(ry[i]-post,0,-sx*abre),1,bl(W_,ombro,ombro*.86,ombro,r=(0,0,sx*6)),bl(IC if gelo else W_,braco[0],braco[1]*.55,braco[0],p=(0,2,0),ay=0))
        f=pc((0,braco[1]*.5+1,0),(-18,0,sx*abre*.9),1,bl(W_,mao,mao*1.05,mao,p=(0,1,0),ay=0),*[bl('b:snow*e2ecf4',mao*.24,mao*.34,mao*.22,p=(-mao*.33+j*mao*.33,mao*.98,-mao*.44)) for j in range(3)]); poe(a,f); poe(tr,a)
    return t
@nome('neve_d',(nev_ori,),'Golem de Neve D: grandalhão, com pernas e braços')
def _(): return neve2((17,11,12),(13,7,10),11,7.6,(5.6,13),8,(5.6,7))
@nome('neve_e',(nev_ori,),'Golem de Neve E: curvado, punhos no chão')
def _(): return neve2((19,12,13),(13,7,11),11.5,9,(6.4,13),9.6,(6,7),post=22,abre=10,ry=(-6,-6))
@nome('neve_f',(nev_ori,),'Golem de Neve F: com blocos de gelo no corpo')
def _(): return neve2((18,12,12.5),(13,7,10),11,8.6,(5.8,14),9,(6,7),gelo=1,post=8,abre=9,ry=(-34,-6))
if __name__=='__main__':
    sai=sys.argv[1]
    for k,(f,o,l) in N.items(): linha(o[0]() if callable(o[0]) else m(*o),f(),k,sai,tam=1.4)
    for b in('ferro','neve'): folha(sai,f'opcoes2-{b}.png',[(f'{sai}/{k}.png',N[k][2]) for k in N if k.startswith(b)])
