#!/usr/bin/env python3
"""Barrigada do Afogado Inchado: de perto, encolhe a barriga, bate com ela e joga o jogador longe. Bicho e texturas: afogado_inchado.py.
Uso: source ambiente.sh; $PY golpe_barrigada.py. Refaz golpe-barrigada.png."""
from golpes_comum import *
def afogado(e,z=0,quadril=0,barriga=0):
    """e: estado de AI.st; quadril: quanto o corpo avança sobre as pernas; barriga: quanto a barriga salta além do corpo"""
    m,T,B=AI.cena(e,gente=False,desloca=z); c=acha(m['p'],'corpo'); c['p']=(c['p'][0],c['p'][1],c['p'][2]-quadril)
    for i in(1,2): b=c['c'][i]; b['p']=(b['p'][0],b['p'][1]+barriga*.25,b['p'][2]-barriga); b['k']=tuple(np.array(b.get('k',(1,1,1)))*(1+.012*barriga))
    return m,T,B
nuvem=lambda ls:pontos('nuvem',[(x,y,z,s,'fumaca') for x,y,z,s in ls])
CENAS=[
 ('1. Aviso: encolhe a barriga',lambda:junta(afogado(AI.st(inc=16,cab=2,inf=-1.3,boch=.7,bracos=1,passo=.3),quadril=-3.5,barriga=-4),jogador(-30))),
 ('2. Barrigada!',lambda:junta(afogado(AI.st(inc=-24,cab=-6,inf=.9,bracos=.75,passo=.9),z=-6,quadril=7,barriga=6),jogador(-43,y=3,r=(-24,0,0),bracos='voa',pernas=(-38,-18)),estrela(0,2,-37,11))),
 ('3. O jogador voa longe',lambda:junta(afogado(AI.st(inc=-10,cab=4,inf=.35,bracos=.35,passo=.5),z=-6,quadril=2,barriga=1),jogador(-104,y=26,r=(-62,0,10),bracos='voa',pernas=(-40,-12)),nuvem([(1,11,-52,4),(-3,6,-60,4),(3,1,-69,3),(-1,-3,-79,3),(1,-6,-88,2),(0,20,-46,3)])))]
if __name__=='__main__':
    cs=[(l,poe(f(),(0,0,d))) for (l,f),d in zip(CENAS,(12,18,48))]
    salva(AQUI+'/golpe-barrigada.png',[linha([foto_chao(c,90,5.4,1500,6) for _,c in cs],[l for l,_ in cs]),linha([foto_chao(c,40,5.4,1500,14) for _,c in cs],['3/4']*3)])
