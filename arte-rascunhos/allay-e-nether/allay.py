#!/usr/bin/env python3
"""Allay Mutante, segunda proposta: no estilo do Allay do jogo. Uso: allay.py <pasta> <allay.rgba de referência>"""
import sys,os,math,numpy as np,gerar
from gerar import monta,foto,png,quads,cor,MAT
from modelos import C,P,par
gerar.RES=os.path.join(os.path.dirname(os.path.abspath(__file__)),'saida')
H=lambda *c:[cor(x) for x in c]
def deg(cs,t): t=min(max(t,0),.999)*(len(cs)-1); i=int(t); return cs[i]*(1-(t-i))+cs[i+1]*(t-i)
antes=gerar.pinta
def pinta(mat,face,w,h,rng):
    if not mat.startswith('al_'): return antes(mat,face,w,h,rng)
    a=np.zeros((h,w,4)); lado=face in('dir','esq')
    for y in range(h):
        for x in range(w):
            bx,by=(x//2*2+1)/w,(y//2*2+1)/h; j=((x//2*7+y//2*13)%5-2)*.012; al=255      # blocos de 2 px, como a textura original ampliada
            if mat=='al_cab':
                if face=='cima': c=deg(H('#4df3f8','#64fbff','#9cfcff'),by*.6+(1-abs(bx-.5)*2)*.35)
                elif face=='baixo': c=cor('#1ea7db') if .2<bx<.8 and .2<by<.8 else cor('#28b3e8')
                elif face=='tras': c=deg(H('#3ee5ea','#64fbff','#80fcff'),1-abs(bx-.5)*2)*(1-.12*by)
                elif lado:
                    c=deg(H('#4ce9ff','#4ce9ff','#3de0f7','#36d7ee'),by)
                    if by>.45 and abs(bx-.5)<(by-.3)*.75: c=deg(H('#28b3e8','#22cfff'),(by-.45)*2)
                else: c=deg(H('#9cfcff','#64fbff','#3de0f7','#4ce9ff','#2cd5ec'),by+(abs(bx-.5)<.3)*.12)
            elif mat=='al_corpo': c=deg(H('#1ea7db','#28b3e8','#3487c0','#4dabec'),by+j*4)
            elif mat=='al_membro': c=deg(H('#22cfff','#10c1ff','#28b3e8') if (x//2)%2 else H('#50d9ff','#46d0ff','#28c7ff'),by)
            elif mat=='al_saia':
                c=deg(H('#2983d1','#2e87d6','#4b9be6'),by); al=165
                if face in('cima','baixo'): al=0
                elif y>=h-[5,1,3,0,4,2,5,1][(x//2+(3 if lado else 0))%8]: al=0
            else: c=cor('#22cfff'); al=0
            a[y,x,:3]=np.clip(c*(1+j)*(.9 if face=='baixo' else 1),0,255); a[y,x,3]=al
    if mat.startswith('al_asa') and face in('frente','tras'):
        # raminho: nervura principal que sobe e galhos que pendem
        def tr(x0,y0,x1,y1,g,c0,c1):
            n=60
            for k in range(n+1):
                t=k/n; X=x0+(x1-x0)*t; Y=y0+(y1-y0)*t; c=cor(c0)*(1-t)+cor(c1)*t
                for dy in range(g):
                    for dx in range(g):
                        xx,yy=int(X*(w-g)+dx),int(Y*(h-g)+dy)
                        if 0<=xx<w and 0<=yy<h: a[yy,xx,:3]=c; a[yy,xx,3]=245
        g=2 if w<22 else 3
        tr(.12,.42,.32,.95,g,'#28b3e8','#429bda'); tr(.38,.33,.55,.8,g,'#28b3e8','#429bda'); tr(.66,.2,.82,.58,g,'#22cfff','#429bda')
        tr(0,.45,.7,.2,g,'#4ce9ff','#22cfff'); tr(.7,.2,1,0,g,'#22cfff','#9cfcff'); tr(.7,.2,1,.3,g,'#22cfff','#28b3e8')
        if (face=='frente')==mat.endswith('_d'): a=a[:,::-1]
    return a
gerar.pinta=pinta
def olhos(w):      # dois olhos brancos, em pé, na metade de baixo do rosto: nada de boca
    l=round(w/5) or 1; al=round(w*.4); y=round(w*.44); m=(w-2*l-max(2,round(w/4)))//2; return [('frente',m,y,l,al,'#ffffff','brilho'),('frente',w-m-l,y,l,al,'#ffffff','brilho')]
def cab(n,pv,rot,w,dx=0,dz=0): return P('cabeca%s'%n,pv,rot,[C(-w/2+dx,-w,-w/2+dz,w,w,w,'al_cab',*olhos(w))])
def lado(ps,nome):
    def tr(p,s): p['c']=[dict(c,m=c['m']+s) if c['m']=='al_asa' else c for c in p['c']]; return p
    return [tr(ps[0],'_e'),tr(ps[1],'_d')]
def asas(y=-2,l=24,a=18): return lado(par(P('asa_e',(1.5,y,3),(0,-28,-14),[C(0,-a*.55,0,l,a,1,'al_asa')])),'')+lado(par(P('asa_e2',(1.5,y+4,3),(0,-24,16),[C(0,-a*.3,0,l-6,a-4,1,'al_asa')])),'')
def bracos(y=-5): return par(P('braco_e',(3.5,y,0),(-8,0,-34),[C(0,0,-2,3,11,4,'al_membro')]))+par(P('braco_e2',(3,y+4,-1),(-48,0,-14),[C(0,0,-2,3,9,3,'al_membro')]))
def pernas(): return par(P('perna_a_e0',(2.4,8,-1.6),(-10,0,-5),[C(-1.5,0,-1.5,3,11,3,'al_membro')]))+par(P('perna_b_e1',(2.4,8,1.8),(18,0,-7),[C(-1.5,0,-1.5,3,10,3,'al_membro')]))
def corpo(cabs,**k): return [P('corpo',(0,3,0),(5,0,0),[C(-3.5,-6,-2.5,7,9,5,'al_corpo'),C(-4.5,2,-3.5,9,11,7,'al_saia')],cabs+bracos()+asas(**k)+pernas())]
V={
'a':('Versão A: uma grande e três em volta',corpo([cab('',(0,-6,0),(0,0,0),12),cab('2',(5.5,-7,.5),(0,-8,16),10,5),cab('3',(-5.5,-7,.5),(0,8,-16),10,-5),cab('4',(0,-17.5,.5),(-4,0,0),9)])),
'b':('Versão B: uma para cada lado',corpo([cab('',(0,-6,0),(0,0,0),10,0,-6),cab('2',(0,-6,0),(0,-90,0),10,0,-6),cab('3',(0,-6,0),(0,90,0),10,0,-6),cab('4',(0,-6,0),(0,180,0),10,0,-6)],y=0)),
'c':('Versão C: quatro lado a lado',corpo([cab('',(-4.8,-7,0),(0,0,-3),9),cab('2',(4.8,-7,0),(0,0,3),9),cab('3',(-9,-5,0),(0,6,-22),8,-4),cab('4',(9,-5,0),(0,-6,22),8,4)])),
}
if __name__=='__main__':
    sai=sys.argv[1]; os.makedirs(sai,exist_ok=True)
    o=dict(tam=(32,32),p=[P('c',(0,0,0),(0,0,0),[C(-1.5,0,-1,3,4,2,'x'),C(-1.5,0,-1,3,5,2,'x'),C(-2.5,-5,-2.5,5,5,5,'x')],[P('d',(-1.75,.5,0),(0,0,8),[C(-.75,-.5,-1,1,4,2,'x')]),P('e',(1.75,.5,0),(0,0,-8),[C(-.25,-.5,-1,1,4,2,'x')]),P('f',(-.5,0,.6),(0,-35,0),[C(0,1,0,0,5,8,'x')]),P('g',(.5,0,.6),(0,35,0),[C(0,1,0,0,5,8,'x')])])])
    c=o['p'][0]['c']; c[0]['uv']=(0,10); c[1]['uv']=(0,16); c[2]['uv']=(0,0)
    for p,u in zip(o['p'][0]['f'],[(23,0),(23,6),(16,14),(16,14)]): p['c'][0]['uv']=u
    TO=np.fromfile(sys.argv[2],np.uint8).reshape(32,32,4).astype(float)
    itens=[('o','Allay original do jogo',o,TO,np.zeros_like(TO))]
    for k,(r,p) in V.items(): m=dict(tam=(128,64),p=p); T,B=monta('allay_'+k,m); itens.append((k,r,m,T,B))
    for k,r,m,T,B in itens:
        q=list(quads(m['p'])); ys=[(a[0]+v)[1] for a in q for v in(0,a[1],a[2],a[1]+a[2])]; alt=max(ys)-min(ys); meio=(max(ys)+min(ys))/2
        for p in m['p']: p['p']=(p['p'][0],p['p'][1]-meio+2,p['p'][2])
        f=np.concatenate([foto(m,T,B,y,400,290/alt,8) for y in(0,35,205)],1); png(f'{sai}/{k}.png',np.concatenate([f,np.full(f.shape[:2]+(1,),255)],2)); print(r,round(alt/16,1))
