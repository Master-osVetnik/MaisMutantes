#!/usr/bin/env python3
"""Piglin Bárbaro Mutante mais ameaçador, ao lado do Rei do ouro. Uso: barbaro4.py <pasta> <referências>"""
import sys
exec(open('piglin3.py').read().split("# C: cabeção")[0])
b_='piglin_brute'; pd='gilded_blackstone'; nt='netherite_layer_1'
def chifre(n,x,y,z,rx,rz,l=1.): return P('ch'+n,(x,y,z),(rx,0,rz),[B('hoglin',(10,13),-1,-11,-1,2,11,2,(1.5,l,1.5))])
def cran(n,x,y,z,l,rz=0): return P('cr'+n,(x,y,z),(0,0,rz),[B('skeleton',(0,0),-4,0,-4,8,8,8,l/8)])
def barb(tipo):
    s=(3.3,1.75,3.1); br=(2.5,2.25,2.5)
    cab=pcab(b_,1.45,(-22,0,0),(0,5,-8),3.4)
    omb=lambda l: P('om%d'%l,(16.5*l,0,0),(0,0,14*l),[bloco(pd,-5.5,-6,-5.5,11)],[chifre('a%d'%l,3*l,-5,0,0,24*l,1.1),chifre('b%d'%l,-2.5*l,-5,3,0,6*l,.75)])
    if tipo=='dois': ar1=[dict(mao(21,'golden_axe',0,38,-2.5),r=(0,0,-30))]; ar2=[dict(mao(21,'golden_axe',0,38,2.5),r=(0,0,30))]; r1,r2=(-46,0,14),(-46,0,-14)
    else:
        l=46; m=item('golden_axe',l,(5,10)); 
        for k in list(m): k2=dict(k); y0,z0=k['p'][1],k['p'][2]; e=k['t'][0]; k2['p']=(k['p'][0],z0+e,y0-e); m.append(k2)       # segunda lâmina, espelhada pelo cabo
        ar1=[P('mao',(-2.5,21,0),(0,0,-38),m)]; ar2=[]; r1,r2=(-40,0,22),(-30,0,-20)
    a=lambda l,r,ar: P('b%d'%l,(16*l,5,0),r,pbra(b_,l,br)+[ouro(nt,(40,16),-3 if l<0 else -1,-2,-2,4,12,4,br,.9,l>0)],ar)
    return [P('c',(0,-17,3),(21,0,0),ptro(b_,s),[cab,omb(-1),omb(1),a(-1,r1,ar1),a(1,r2,ar2),
        
        *[P('es%d'%i,(0,y,6),(55,0,0),[B('hoglin',(10,13),-1,-11,-1,2,11,2,(1.6,k,1.6))]) for i,(y,k) in enumerate(((3,.9),(9,.8),(15,.6)))]])]+pernas(b_,(2.3,1.55,2.3),7.5,5.4,5)
rei=V['b'][1]; L=[]
for t in('dois','carrasco'):
    m=barb(t); e=min(foto(m,y,440,larg=460)[1] for y in(0,35,205)); f=np.concatenate([foto(rei,0,esc=e*.8)[0]]+[foto(m,y,esc=e)[0] for y in(0,35,205)],1); png(f'{sai}/{t}.png',np.concatenate([f,np.full(f.shape[:2]+(1,),255)],2))
