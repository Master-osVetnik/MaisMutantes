"""Esqueleto A (Braço-Arco), segunda rodada: a mesma ideia com três peles de mais contraste. a('1'|'2'|'3', pose)
1 Marfim   2 Braço Velho   3 Tutano Aceso.  Medidas e regras iguais às de esqueleto.py (que guarda a A original)."""
from esqueleto import *
rampa=lambda *c:[cor(x) for x in c]                # do claro ao escuro: luz, claro, meio, sombra, beirada
COR={
 '1':dict(osso=rampa('#f6eed6','#e8dcbc','#cdbd97','#94815f','#5b4a36'),raiz=None,ponta=None,junta=rampa('#8d7757','#75603f','#5d4a33','#463626','#33271c'),vao='#17110d',fio='#8c2f22',olho='#120d0a',luz=None),
 '2':dict(osso=rampa('#f2f2ee','#dededa','#bcbcb8','#82827f','#4b4b4a'),raiz=rampa('#e6d8ac','#d3c28f','#ab9866','#74643f','#453a25'),ponta=rampa('#a08c66','#857250','#65543a','#453826','#2b2218'),junta=rampa('#a3a39f','#8a8a87','#6c6c6a','#50504f','#3a3a3a'),vao='#141414',fio='#f0e3bd',olho='#101010',luz=None),
 '3':dict(osso=rampa('#eef0ea','#d6d9d2','#aeb2ac','#717671','#3d423f'),raiz=rampa('#8f938c','#70746e','#535752','#363938','#1f2221'),ponta=rampa('#fbfbf4','#eceee6','#cdd0c8','#8b8f89','#4d524e'),junta=rampa('#6f7571','#5b605d','#474c49','#343836','#242826'),vao='#0f1211',fio='#ffb03a',olho='#0d0f0e',luz='#ffb03a')}
mis=lambda a,b,t:[x*(1-t)+y*t for x,y in zip(a,b)]
def _pele(R,modo,claro=0,ab=0):
    """osso com miolo claro, veio e beirada escura: o contraste vem do volume, sem desenho por cima"""
    def f(face,w,h,rng):
        t=np.zeros((h,w,4)); t[...,3]=255; topo=face in('cima','baixo'); dei=modo=='deitado' and not topo
        n,l=(h,w) if dei else (w,h); a=np.zeros((l,n,3))
        for i in range(n):
            b=min(i,n-1-i); k=(2.3 if b==0 else .9 if b==1 else (.3 if (i%3) else .9)) if n>3 else (1.3 if b==0 else .4)
            if modo in('junta','costela') or topo: k=1.4 if b==0 and n>3 else .8
            for j in range(l):
                q=min(4,max(0,k-claro+rng.uniform(-.25,.25)+(.7 if modo=='junta' and not topo and j==l-1 else 0))); g=int(min(q,3)); a[j,i]=R[g]*(1-q+g)+R[g+1]*(q-g)
        if modo in('haste','deitado') and not topo:
            for _ in range(l*n//34): i,j=rng.randrange(n),rng.randrange(l); a[j:j+rng.randrange(1,4),i]=R[3]
        t[...,:3]=(a.transpose(1,0,2) if dei else a)*gerar.LUZ[face]**.6
        if modo=='costela':
            if topo: t[2:h-2,2:w-2,3]=0
            elif h>1: t[-1,:,:3]=R[3]*gerar.LUZ[face]**.6
        return t
    return f
def _cranio(R,face_,w,h,rng):
    """o crânio do jogo com a escala de cinza esticada: mesmas manchas, mais claro em cima e mais escuro embaixo e nas beiradas"""
    a=_mat_(CR,face_,w,h,rng); g=a[...,:3].mean(-1)/gerar.LUZ[face_]**.55; k=np.clip((205-g)/(205-112),0,1)**.9*3.6; i=np.minimum(k.astype(int),3); f=(k-i)[...,None]; Q=np.array(R); a[...,:3]=(Q[i]*(1-f)+Q[i+1]*f)*gerar.LUZ[face_]**.6; return a
from comum import _mat as _mat_
def _liso(c,face,w,h,rng): a=np.zeros((h,w,4)); a[...,:3]=cor(c); a[...,3]=255; return a
def _vinco(base,vao):
    def f(face,w,h,rng):
        t=base(face,w,h,rng)
        if face not in('cima','baixo'): t[h//2,:,:3]=cor(vao)
        return t
    return f
import functools
for v,c in COR.items():
    n='e'+v; D=DESENHO; D[n+'cr']=functools.partial(_cranio,c['osso']); D[n+'vao']=functools.partial(_liso,c['vao'])
    for m in('haste','deitado','costela'): D[n+m]=_pele(c['osso'],m)
    D[n+'no']=_pele(c['osso'],'junta'); D[n+'junta']=_vinco(D[n+'no'],hexa(c['osso'][4]))
    r,p=c['raiz'] or mis(c['osso'],c['junta'],.45),c['ponta'] or c['osso']; D[n+'umero']=_pele(mis(c['osso'],r,.55),'haste')
    for i in range(4): D[f'{n}arco{i}']=_pele(mis(r,p,i/3),'haste')
    D[n+'cotovelo']=_vinco(_pele(r,'junta'),c['vao']); D[n+'punho']=_vinco(_pele(mis(p,c['osso'],.5),'junta'),hexa(c['osso'][4])); D[n+'dedo']=_pele(c['osso'],'haste',.5)
    if c['luz']: ACESO[n+'fio']=(c['luz'],c['luz'],255)
    else: D[n+'fio']=functools.partial(_liso,c['fio'])
def cil(n,a,b,w,mat,no=None,mno=None,frente=(0,0,-1),passa=0):
    """osso de a até b; no=(começo,fim) põe junta escura na ponta"""
    q=osso(n,a,b,w,mat=mat,no=no or (0,0),frente=frente,passa=passa)
    for c in q['c'][1:]: c['m']=mno
    return q
def a(v,pose='parado'):
    at=pose=='ataque'; k='e'+v; c=COR[v]; J=k+'junta'; H=k+'haste'
    if at: omb,cot,F_,S_=v3(9,-17,-2),v3(9,-17,-21),v3(0,0,-1),v3(.04,-1,0)
    else: omb,cot,F_,S_=v3(9,-16,0),v3(22,-6,-6),uni(v3(.88,0,-.48)),uni(v3(.06,-1,.02))
    F_=uni(F_-S_*(F_@S_)); g=lambda s,f:cot+S_*s+F_*f; puxa=13 if at else 0
    pt=[(1.5,0),(9,-.5),(18,-5),(24,-11)] if not at else [(1.5,0),(8.5,-2.5),(15.5,-9.5),(19,-17)]
    ps=[]
    for s,l,rx in((-1,'d',0),(1,'e',-6 if not at else -14)): ps.append(P('perna_'+l,(4.5*s,2,0),(rx,0,-3.5*s),[C(-2.5,0,-2.5,5,22,5,H),C(-3,8.5,-3,6,3,6,J),C(-3,20,-4.5,6,2,7,k+'no')]))
    ps+=[P('quadril',(0,0,0),(0,0,0),[C(-8,-2,-4,16,5,8,k+'no',*[(f,x,y,l,1,c['vao']) for f in('frente','tras') for x,y,l in((7,2,2),(6,3,4),(5,4,6))])]),
        P('corpo',(0,-1,0),(5,0,3 if not at else 0),[C(-2,-18,1,4,18,4,H),*[C(-w/2,y,-5+(16-w)/2,w,2,10-(16-w)//2,k+'costela') for y,w in((-15,16),(-11,16),(-7,14))],C(-6,-15,-3,12,10,5,k+'vao'),C(-1.5,-15,-5.5,3,8,2,k+'no'),C(-11,-19,-3,22,3,6,k+'deitado')])]
    e=[(f,x,y,l,h,c['olho'] if t!='#808080' else c['vao']) for f,x,y,l,h,t in ROSTO]
    if c['luz']: e+=[('frente',2,5,1,1,c['luz'],'brilho'),('frente',9,5,1,1,c['luz'],'brilho')]
    ps.append(P('cabeca',(-1,-19,-2),(4,0,4) if not at else (0,8,8),[C(-6,-12,-6,12,12,12,k+'cr',*e)]))
    # braço que virou arco: úmero, cotovelo escuro e os dois ossos do antebraço saindo dele, cada um para um lado, com meia mão na ponta
    fr=(0,-1,0) if at else (0,0,-1); ps.append(cil('umero',omb,cot-uni(cot-omb)*1,5,H,(1,0),J,fr)); q=ps[-1]['c'][0]; L=q['t'][1]; m=L//2; ps[-1]['c'][0]=C(-2.5,0,-2.5,5,m,5,H); ps[-1]['c'].append(C(-2.5,m,-2.5,5,L-m,5,k+'umero'))   # o osso já vai mudando de cor antes do cotovelo
    ps.append(P('cotovelo',tuple(cot),euler(eixo(-S_,F_)),[C(-3.5,-2.5,-4,7,5,7,k+'cotovelo'),C(-2,-1,-4.6,4,2,1,k+('fio' if c['luz'] else 'vao'))]))
    for s,n in((1,'cima'),(-1,'baixo')):
        for i,w in enumerate((6,5,4)): ps.append(cil(f'arco_{n}{i}',g(s*pt[i][0],pt[i][1]),g(s*pt[i+1][0],pt[i+1][1]),w,f'{k}arco{i}',frente=F_,passa=1))
        x,y=pt[3]; ps.append(P('punho_'+n,tuple(g(s*x,y)),euler(eixo(S_*s,F_)),[C(-2.5,-1.5,-2.5,5,3,5,k+'punho')]))
        L=3.6 if at else 5
        for q,(d,ff) in enumerate(((L,-1.5),(L-.4,1.2),(L-1.6,3.6)) if s>0 else ((L-.6,-1),(L-1.2,2.2))): ps.append(cil(f'dedo_{n}{q}',g(s*x,y+(ff*.4)),g(s*(x+d),y+ff),2 if q<2 else 1,k+'dedo',frente=F_))
    t1,t2=g(pt[3][0],pt[3][1]-2),g(-pt[3][0],pt[3][1]-2); no_=g(0,pt[3][1]-2-puxa); F=k+'fio'; fi=lambda n,p,q:P(n,tuple(p),euler(eixo(q-p)),[C(-.5,0,-.5,1,round(np.linalg.norm(q-p)),1,F)])
    ps+=[fi('corda1',t1,no_),fi('corda2',t2,no_)] if at else [fi('corda1',t1,t2)]
    od=v3(-10,-17,0)
    if at:
        co=v3(-15,-19,13); ps+=[cil('braco_d',od,co,4,H,(1,1),J,(0,-1,0)),cil('ante_d',co,no_,4,H,(0,1),k+'no',(0,-1,0))]
        fl=flecha('flecha',no_,g(0,10))
        for q in fl['c']: q['m']=k+'dedo'
        ps.append(fl)
    else: co=v3(-13,-5,2); ps+=[cil('braco_d',od,co,4,H,(1,1),J),cil('ante_d',co,v3(-13,7,-3),4,H,(0,1),k+'no')]
    return dict(tam=(128,128),p=ps)
