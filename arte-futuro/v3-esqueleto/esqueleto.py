"""Esqueleto Mutante: a() Braço-Arco, b() Corpo de Arco, c() Crânio Pesado. pose: 'parado' ou 'ataque'.
Medidas em pixels do modelo: y para baixo, chão em 24, frente em z negativo. Peças em posição absoluta (na hora do código, pendurar uma na outra)."""
from comum import *
SK='skeleton/skeleton'
_k=desenho.tex(SK).copy(); _k[12,[9,10,13,14],:3]=_k[14,9:15,:3]=_k[13,[11,12],:3]=_k[11,11,:3]; T_['cranio']=_k; CR='p:cranio:0,0,8,8,8'
TOM=[np.array([v]*3,float) for v in(212,188,168,146,124)]          # cinzas do esqueleto do jogo, do claro ao escuro
def _osso(deitado,claro=0):
    def f(face,w,h,rng):
        a=np.zeros((h,w,4)); a[...,3]=255; ponta=face in('cima','baixo')
        n,l=(h,w) if deitado and not ponta else (w,h); t=np.zeros((l,n,3))
        for i in range(n):                         # veios ao comprido, como nas pernas do esqueleto
            b=1+[0,.45,.8][(i*2+(i//3))%3]+(.35 if i in(0,n-1) else 0)-claro; b=max(0,b); k=TOM[int(b)]*(1-b%1)+TOM[int(b)+1]*(b%1)
            for j in range(l): t[j,i]=k*(1+rng.uniform(-.025,.025))
        if not ponta:
            for _ in range(max(1,l*n//26)): i,j=rng.randrange(n),rng.randrange(l); t[j:j+rng.randrange(1,4),i]=TOM[rng.choice((0,3))]
        else: t[:]=TOM[1]; t[1:-1,1:-1]=TOM[2]
        a[...,:3]=(t.transpose(1,0,2) if deitado and not ponta else t)*gerar.LUZ[face]**.6; return a
    return f
DESENHO['haste']=_osso(False); DESENHO['deitado']=_osso(True); DESENHO['claro']=_osso(False,1)
def _dedo(face,w,h,rng): a=DESENHO['claro'](face,w,h,rng); a[...,:3]=np.minimum(a[...,:3]*1.1,236); return a
DESENHO['dedo']=_dedo
def _junta(face,w,h,rng):
    a=np.zeros((h,w,4)); a[...,3]=255
    for y in range(h):
        for x in range(w): a[y,x,:3]=TOM[2 if y==h-1 and face not in('cima','baixo') else rng.choice((0,1,1,1,1,1,2))]*gerar.LUZ[face]**.6
    return a
DESENHO['junta']=_junta
def _costela(aberta):
    def f(face,w,h,rng):
        a=_junta(face,w,h,rng); a[...,:3]*=.96
        if face in('cima','baixo'):
            a[2:h-2,2:w-2,3]=0
            if aberta: a[h-2:,w//2-aberta:w//2+aberta,3]=0
        elif face=='frente' and aberta: a[:,w//2-aberta:w//2+aberta,3]=0
        return a
    return f
DESENHO['costela']=_costela(0); DESENHO['costela_ab']=_costela(3)
def _fio(face,w,h,rng): a=np.zeros((h,w,4)); a[...,:3]=cor('#e6e1d2')*gerar.LUZ[face]**.4; a[...,3]=255; return a
DESENHO['fio']=_fio
def _escuro(face,w,h,rng): a=np.zeros((h,w,4)); a[...,:3]=cor('#2b2b2b'); a[...,3]=255; return a
DESENHO['escuro']=_escuro
v3=lambda *p:np.array(p,float)
def osso(n,a,b,w,p=None,mat='haste',no=(1,1),frente=(0,0,-1),passa=0):
    """osso de a até b, com nó nas pontas"""
    a,b=np.array(a,float),np.array(b,float); p=p or w; L=max(1,round(np.linalg.norm(b-a)+passa)); q=[C(-w/2,0,-p/2,w,L,p,mat)]
    if no[0]: q.append(C(-w/2-.5,-1.5,-p/2-.5,w+1,3,p+1,'junta'))
    if no[1]: q.append(C(-w/2-.5,L-1.5,-p/2-.5,w+1,3,p+1,'junta'))
    d=uni(b-a); f=frente if abs(d@uni(frente))<.95 else (0,-1,0)
    return P(n,tuple(a),euler(eixo(d,f)),q)
def fio(n,a,b): return osso(n,a,b,1,mat='fio',no=(0,0))
def flecha(n,a,b):
    """lasca de osso que ele atira: comprida, afinando"""
    a,b=np.array(a,float),np.array(b,float); L=round(np.linalg.norm(b-a)); return P(n,tuple(a),euler(eixo(b-a,(0,-1,0))),[C(-1,0,-1,2,L-4,2,'claro'),C(-1.5,-1,-1.5,3,4,3,'junta'),C(-.5,L-4,-.5,1,4,1,'claro')])
# o mesmo rosto do jogo, no lugar equivalente de uma cara de 12 pixels
ROSTO=[('frente',1,5,3,2,'#3d3d3d'),('frente',8,5,3,2,'#3d3d3d'),('frente',5,7,2,1,'#808080'),('frente',2,9,8,1,'#3d3d3d')]
def cranio(p,rot,s=12,*f): return P('cabeca',p,rot,[C(-s/2,-s,-s/2,s,s,s,CR,*ROSTO)],list(f))
# ------------------------------------------------------------------ A
def a(pose='parado'):
    at=pose=='ataque'
    if at: omb,cot,F_,S_=v3(9,-17,-2),v3(9,-19,-22),v3(0,0,-1),v3(.10,-1,0)
    else: omb,cot,F_,S_=v3(9,-16,0),v3(22,-6,-6),uni(v3(.88,0,-.48)),uni(v3(.06,-1,.02))
    F_=uni(F_-S_*(F_@S_)); g=lambda v,f:cot+S_*v+F_*f; puxa=14 if at else 0
    pt=[(0,0),(9,-.5),(18,-5),(24,-11),(28,-11)] if not at else [(0,0),(9,-1.5),(17,-7),(22,-14),(26,-15.5)]
    ps=[P('perna_d',(-4.5,2,0),(0,0,3),[C(-2.5,0,-2.5,5,22,5,'haste'),C(-3,8.5,-3,6,3,6,'junta'),C(-3,20,-4.5,6,2,7,'junta')]),P('perna_e',(4.5,2,0),(-6 if not at else -14,0,-4),[C(-2.5,0,-2.5,5,22,5,'haste'),C(-3,8.5,-3,6,3,6,'junta'),C(-3,20,-4.5,6,2,7,'junta')]),
        P('quadril',(0,0,0),(0,0,0),[C(-8,-2,-4,16,5,8,'junta')]),
        P('corpo',(0,-1,0),(5,0,3 if not at else 0),[C(-2,-18,0,4,18,4,'haste'),C(-8,-15,-5,16,2,10,'costela'),C(-8,-11,-5,16,2,10,'costela'),C(-7,-7,-4,14,2,9,'costela'),C(-1.5,-15,-5.5,3,8,2,'junta'),C(-11,-19,-3,22,3,6,'deitado')]),
        cranio((-1,-19,-2),(4,0,4) if not at else (0,8,8))]
    ps+=[osso('arco_braco',omb,cot-uni(cot-omb)*2,6,mat='haste',no=(1,0),frente=(0,-1,0) if at else (0,0,-1)),P('arco_no',tuple(cot),euler(eixo(-S_,F_)),[C(-3.5,-5,-3.5,7,10,7,'junta')])]
    for s,n in((1,'cima'),(-1,'baixo')):
        for i,w in enumerate((6,5,4)): ps.append(osso(f'arco_{n}{i}',g(s*pt[i][0],pt[i][1]),g(s*pt[i+1][0],pt[i+1][1]),w,mat='haste',no=(0,0),frente=F_,passa=1))
        # a mão se dividiu: dois dedos em cada ponta prendem o tendão
        for k,(df,dv) in enumerate(((0,5),(4,3))): ps.append(osso(f'arco_{n}_dedo{k}',g(s*(pt[3][0]-1),pt[3][1]),g(s*(pt[3][0]+dv),pt[3][1]+df),2,mat='dedo',no=(0,0),frente=F_))
    t1,t2=g(*pt[3]),g(-pt[3][0],pt[3][1]); no_=g(0,pt[3][1]-puxa)
    ps+=[fio('corda1',t1,no_),fio('corda2',t2,no_)] if at else [fio('corda1',t1,t2)]
    od=v3(-10,-17,0)
    if at: co=v3(-15,-19,13); ps+=[osso('braco_d',od,co,4,frente=(0,-1,0)),osso('ante_d',co,no_,4,frente=(0,-1,0)),flecha('flecha',no_,g(0,7))]
    else: co=v3(-13,-5,2); ps+=[osso('braco_d',od,co,4),osso('ante_d',co,v3(-13,7,-3),4)]
    return dict(tam=(128,128),p=ps)
# ------------------------------------------------------------------ B
def b(pose='parado'):
    at=pose=='ataque'; A=18 if at else 13; y0,y1=(1,-23) if not at else (1,-20); zf=9; n=6
    z=lambda t:zf-A*np.sin(np.pi*t)**.85; pt=[v3(0,y0+(y1-y0)*i/n,z(i/n)) for i in range(n+1)]
    ps=[osso(f'coluna{i}',pt[i],pt[i+1],5,mat='haste',no=(1,0),passa=1) for i in range(n)]
    R=lambda i:euler(eixo(pt[i]-pt[i+1],(0,0,-1)))
    for i,w,d,g_ in((1.6,14,7,.30),(2.6,18,9,.30),(3.6,18,9,.30)): k=int(i); ps.append(P(f'costela{k}',tuple(pt[k]+(pt[k+1]-pt[k])*(i-k)),(R(k)[0]*g_,0,0),[C(-w/2,-1,-d,w,2,d+2,'costela_ab')]))
    # quadril e cóccix: a ponta de baixo do arco
    ps+=[P('quadril',(0,2,8),(-8,0,0),[C(-8,-3,-4,16,5,8,'junta')])]
    c0,c1,c2=v3(0,3,10),v3(0,6,16),v3(0,11,20); ps+=[osso('cauda',c0,c1,4,no=(0,0),passa=1),osso('cauda2',c1,c2,3,no=(0,0))]
    top=pt[-1]; ps.append(cranio((0,top[1]+(1 if not at else 0),top[2]-(1 if not at else 3)),(6 if not at else 12,0,0)))
    nuca=top+v3(0,-6,4 if not at else 1); n1=nuca+v3(0,-2,6); n2=n1+v3(0,-5,4); ps+=[osso('nuca',nuca,n1,4,no=(0,0),passa=1),osso('nuca2',n1,n2,3,no=(0,0))]
    no_=v3(0,-10,33) if at else (n2+c2)/2; ps+=[fio('corda1',n2,no_),fio('corda2',c2,no_)] if at else [fio('corda1',n2,c2)]
    o=pt[4]*.4+pt[5]*.6; ps.append(P('ombros',tuple(o),R(4),[C(-12,-1.5,-3,24,3,5,'deitado')]))
    for s,l in((-1,'d'),(1,'e')):
        ob=o+v3(11*s,0,0); co=v3(16*s,-8,16) if at else v3(15*s,-7,7); m=no_+v3(2.5*s,0,0) if at else v3(4*s,-1,17)
        ps+=[osso('braco_'+l,ob,co,4),osso('ante_'+l,co,m,4)]
        q=v3(5*s,3,8); j=v3(6.5*s,12,-1 if not at else -3); p=v3(6*s,22,6)
        ps+=[osso('coxa_'+l,q,j,5,no=(0,1)),osso('perna_'+l,j,p,5,no=(0,0)),P('perna_pe_'+l,(6*s,21,6),(0,0,0),[C(-3,1,-4.5,6,2,7,'junta')])]
    if at: ps.append(flecha('flecha',no_,v3(0,-10,-27)))
    return dict(tam=(128,128),p=ps)
# ------------------------------------------------------------------ C
def c(pose='parado'):
    at=pose=='ataque'; abre=34 if at else 0; W=26
    olhos=[('frente',4,9,6,3,'#3d3d3d'),('frente',16,9,6,3,'#3d3d3d')]
    cab=P('cabeca',(0,-10,3),(-14 if at else 5,0,0 if at else 4),[C(-13,-24,-15,26,16,24,CR,*olhos),C(-11,-27,-12,22,3,18,CR+':0,2'),C(-10,-8,-15.5,20,6,17,CR+':5,8',('frente',8,0,4,2,'#6e6e6e')),C(-9,-2,-14.5,18,3,15,'escuro'),C(-9.5,-3,-1,19,6,4,CR+':5,8')],
        [P('mandibula',(0,-3,3),(abre,0,0),[C(-10,3,-18,20,4,20,CR+':6,8'),C(-11,-5,-4,3,11,6,'junta'),C(8,-5,-4,3,11,6,'junta')]),
         *[P('mao_'+l,(13.5*s,-9,-5),(0,0,0),[C(-1.5,-2,-3.5,3,5,7,'junta'),C(-1,-6,-3.5,2,4,2,'dedo'),C(-1,-7,-1,2,5,2,'dedo'),C(-1,-6,1.5,2,4,2,'dedo')]) for s,l in((-1,'d'),(1,'e'))]])
    Rc=gerar.rot(cab['r'])
    ps=[cab,P('corpo',(0,6,2),(4,0,0),[C(-2,-16,0,4,16,4,'haste'),C(-7,-11,-5,14,2,10,'costela'),C(-7,-7,-5,14,2,10,'costela'),C(-6,-3,-4,12,2,9,'costela'),C(-10,-15,-3,20,3,6,'deitado')]),P('quadril',(0,6,2),(0,0,0),[C(-7,-1,-4,14,4,8,'junta')])]
    for s,l in((-1,'d'),(1,'e')):
        ob=v3(10*s,-7,2); co=v3(19*s,0,-2); m=v3(0,-10,3)+Rc@v3(14.5*s,-7,-5)
        ps+=[osso('braco_'+l,ob,co,4),osso('ante_'+l,co,m,4,no=(0,0))]
        ps+=[osso('perna_'+l,v3(4.5*s,8,2),v3(6.5*s,22,1),5,no=(0,0)),P('perna_pe_'+l,(6.5*s,21,1),(0,0,0),[C(-3,1,-4.5,6,2,7,'junta')])]
    if at:
        for i,(x,y,zz) in enumerate(((0,-9,-19),(-7,-7,-35),(7,-17,-33))): ps.append(flecha(f'flecha{i}',v3(x,y,zz),v3(x*1.5,y-3,zz-14)))
    return dict(tam=(256,128),p=ps)
