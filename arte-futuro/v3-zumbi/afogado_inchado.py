#!/usr/bin/env python3
"""Afogado Mutante escolhido (F, Inchado) e o ataque de vômito.
Uso: source ambiente.sh; $PY afogado_inchado.py [gif]. Refaz afogado-inchado-final.png, afogado-vomito.png e, com 'gif', afogado-vomito.gif."""
from comum import *
import math,random,afogado_simples as W
from comum import _le
assert os.path.basename(AQUI)=='v3-zumbi',AQUI
ALCANCE=5                                          # blocos, do centro do bicho ao centro da poça
def _quads(ps,Rm=np.eye(3),t=np.zeros(3)):
    """como gerar.quads, mas a caixa pode ter 'k': escala em volta do próprio centro (animação, igual ao ModelPart do jogo)"""
    for p in ps:
        t2=t+Rm@np.array(p['p'],float); R2=Rm@gerar.rot(p['r'])
        for c in p['c']:
            q=dict(n='',p=(0,0,0),r=(0,0,0),c=[c],f=[]); k=np.array(c.get('k',(1,1,1)),float); m=np.array(c['p'],float)+np.array(c['t'],float)/2
            for o,a,b,r in _q0([q]): yield t2+R2@(m+(o-m)*k),R2@(a*k),R2@(b*k),r
        yield from _quads(p['f'],R2,t2)
_q0=gerar.quads; gerar.quads=_quads
# ---- o bicho aprovado, só com a gola limpa
def final():
    m,T,B=pronto('afogado_sf',W.f()); corpo=m['p'][0]
    for c in corpo['c']:
        for fc in gerar.FACES:
            x,y,l,a=ret(fc,*c['uv'],*c['t']); n=a if fc=='cima' else 0 if fc=='baixo' else 5
            z=T[y:y+n,x:x+l]; azul=(z[...,2]>z[...,0]+45)&(z[...,3]>0); azul[:2 if fc!='cima' else n]|=(z[:2 if fc!='cima' else n,:,2]>z[:2 if fc!='cima' else n,:,0]+5) if c['t'][0]!=20 else False
            for j,i in np.argwhere(azul):          # cada pixel azul da gola vira o marrom mais perto
                ok=np.argwhere(~azul&(z[...,0]>z[...,2]+15)); 
                if len(ok): v=ok[np.abs(ok-[j,i]).sum(1).argmin()]; z[j,i]=z[v[0],v[1]]
    return m,T,B
BASE=final(); _cs=list(gerar.caixas(BASE[0]['p'])); DY=BASE[0]['p'][0]['p'][1]-8
def _copia(i,y0=0,y1=None):
    def g(face,w,h,rng):
        c=_cs[i]; x,y,l,a=ret(face,*c['uv'],*c['t']); r=BASE[1][y:y+a,x:x+l].copy()
        return r if face in('cima','baixo') else r[y0:y1]
    return g
for i in range(len(_cs)): DESENHO[f'k{i}']=_copia(i)
ICAB=next(i for i,c in enumerate(_cs) if c['t']==(12,12,12)); IBO=ICAB+1
DESENHO['cab_cima']=_copia(ICAB,0,9); DESENHO['cab_queixo']=_copia(ICAB,9,12); DESENHO['boch_d']=lambda f,w,h,r:_copia(IBO)(f,16,h,r)[:,:w]; DESENHO['boch_e']=lambda f,w,h,r:_copia(IBO)(f,16,h,r)[:,-w:]
def _goela(face,w,h,rng): return np.array([[(*cor('#12343a')*rng.uniform(.8,1.15),255) for _ in range(w)] for _ in range(h)])
DESENHO['goela']=_goela
# ---- o vômito: água do jogo, turva, com alga e bolhas
AGUA=desenho.tex('b:water_still')[...,:3]/177*cor('#4f9c86'); ALGA=desenho.tex('b:kelp'); ALGA=ALGA[ALGA[...,3]>100][:,:3]
def _liquido(face,w,h,rng):
    ox,oy=rng.randrange(16),rng.randrange(16); a=np.zeros((h,w,4)); a[...,3]=255
    a[...,:3]=AGUA[(np.arange(h)[:,None]+oy)%16,(np.arange(w)[None]+ox)%16]
    for _ in range(max(1,w*h//16)): x,y=rng.randrange(w),rng.randrange(h); a[y,x:x+rng.randrange(1,4),:3]*=.80
    for _ in range(max(1,w*h//22)):                # pedaços de alga
        x,y=rng.randrange(w),rng.randrange(h); v=rng.randrange(2); a[y:y+(3 if v else 1),x:x+(1 if v else 3),:3]=ALGA[rng.randrange(len(ALGA))]
    for _ in range(max(1,w*h//45)): x,y=rng.randrange(w),rng.randrange(h); a[y,x,:3]=cor('#bff0e2')
    a[...,:3]=np.clip(a[...,:3]*gerar.LUZ[face]**.4,0,255); return a
def _poca(face,w,h,rng):
    a=_liquido(face,w,h,rng)
    if face!='cima': a[...,3]=0; return a
    f=[rng.uniform(0,6.28) for _ in range(3)]
    for y in range(h):
        for x in range(w):
            u,v=(x+.5-w/2)/(w/2),(y+.5-h/2)/(h/2); t=math.atan2(v,u); r=math.hypot(u,v); b=.84+.07*math.sin(3*t+f[0])+.05*math.sin(5*t+f[1])+.03*math.sin(9*t+f[2])
            if r>b: a[y,x,3]=0
            elif r>b-.07: a[y,x,:3]*=.78
            elif r<b-.12 and r>b-.18: a[y,x,:3]=a[y,x,:3]*.75+cor('#bff0e2')*.25
    return a
for i in range(4): DESENHO[f'liq{i}']=_liquido
DESENHO['poca']=_poca
DESENHO['folha']=lambda f,w,h,r:np.array([[(*ALGA[r.randrange(len(ALGA))],255) for _ in range(w)] for _ in range(h)]).reshape(h,w,4)
DESENHO['bolha']=lambda f,w,h,r:np.array([[(*cor('#bff0e2' if (x+y)%2 else '#8fd8cc'),255) for x in range(w)] for y in range(h)]).reshape(h,w,4)
def st(inc=0,cab=3,inf=0,boch=0,boca=0,jato=None,poca=0,bracos=0,passo=0): return dict(inc=inc,cab=cab,inf=inf,boch=boch,boca=boca,jato=jato,poca=poca,bracos=bracos,passo=passo)
G=.0105*2
def arco(b0):
    """trajeto do jato: da boca até o chão, na distância do alcance"""
    alvo=np.array([0,24,-ALCANCE*16.-7]); vy=-.62; h=alvo[1]-b0[1]; T_t=(-vy+math.sqrt(vy*vy+2*G*h))/G; vz=(alvo[2]-b0[2])/T_t
    return T_t,lambda t:np.array([0,b0[1]+vy*t+G*t*t/2,b0[2]+vz*t]),lambda t:np.array([0,vy+G*t,vz])
def jogador():
    s='p:steve:'; bp=lambda n,x,y,r,uv,c:P(n,(x,y,0),r,[C(*c,s+uv)])
    return P('jogador',(0,0,-ALCANCE*16-1),(0,180,0),[C(-4,0,-2,8,12,4,s+'16,16,8,12,4'),C(-4,-8,-4,8,8,8,s+'0,0,8,8,8')],[bp('j_bd',-6,2,(-14,0,8),'40,16,4,12,4',(-2,-2,-2,4,12,4)),bp('j_be',6,2,(-14,0,-8),'40,16,4,12,4',(-2,-2,-2,4,12,4)),bp('j_pd',-2,12,(6,0,0),'0,16,4,12,4',(-2,0,-2,4,12,4)),bp('j_pe',2,12,(-6,0,0),'0,16,4,12,4',(-2,0,-2,4,12,4))])
_le('steve','entity/player/wide/steve')
def cena(e,gente=True,desloca=36):
    m=W.f(); i=0
    for c in gerar.caixas(m['p']): c['m']=f'k{i}'; i+=1
    corpo,pd,pe=m['p']; cab,bd,be=corpo['f']
    for p in m['p']: p['p']=(p['p'][0],p['p'][1]+DY,p['p'][2])
    Rt=gerar.rot((e['inc'],0,0)); corpo['r']=(e['inc'],0,0); k=1+.13*e['inf']
    for j,c in enumerate(corpo['c']): c['k']=(k,1+.05*e['inf'],k*(1+.05*e['inf']))
    Rc=gerar.rot((e['cab'],0,-4)); cab['r']=euler(Rt.T@Rc); cab['p']=(0,-25-1.2*max(0,e['inf'])-2.6*e['boca'],-2-5*e['boca'])
    for s,q in((-1,bd),(1,be)):
        a,b=np.array([.62*s,.72,-.35]),np.array([.9*s,.15,.42]); v=e['bracos']; q['r']=rel(Rt,eixo(a+(b-a)*v)); q['p']=(s*(13+1.5*max(0,e['inf'])),-19,0)
    pd['r']=(-7-14*e['passo'],4,1.5); pe['r']=(8+8*e['passo'],-4,-1.5)
    boch=cab['c'][1]; olhos=cab['c'][0]['e']; kb=1+.32*e['boch']
    if e['boca']>.02:                              # a boca do próprio rosto abre: a cabeça se divide na linha da boca
        o=[x for x in olhos if x[2]+x[4]<=9]; ln=[(x[0],x[1],x[2]-9,*x[3:]) for x in olhos if x[2]>=9]; ab=40*e['boca']
        cab['c']=[C(-6,-11,-6.5,12,9,12,'cab_cima',*o),C(-5,-2.2,-5.5,10,2+int(round(6*e['boca'])),10,'goela'),dict(C(-8,-5,-5.5,2,6,10,'boch_d'),k=(kb,kb,1)),dict(C(6,-5,-5.5,2,6,10,'boch_e'),k=(kb,kb,1))]
        cab['f'].append(P('queixo',(0,-2,4.5),(ab,0,0),[C(-6,0,-11,12,3,12,'cab_queixo',*ln),C(-5,-.2,-10,10,1,10,'goela')]))
    else: boch['k']=(kb,1+.25*e['boch'],1+.12*e['boch'])
    d=24-max(q.max() for q in [np.array([v[1] for o,a,b,_ in _qs([pd,pe]) for v in(o,o+a,o+b,o+a+b)])])
    for p in m['p']: p['p']=(p['p'][0],p['p'][1]+d,p['p'][2])
    boca=np.array(corpo['p'])+Rt@np.array(cab['p'])+Rc@np.array([0,1.5,-7.]); ps=list(m['p']); rng=random.Random(5)
    if e['jato']:
        t0,t1=e['jato']; TT,pos,vel=arco(boca); n=0; t=t0*TT; fim=min(t1,.955)*TT
        while t<fim:
            u=t/TT; l=int(round(5+4.5*u)); v=vel(t); x=rng.uniform(-.5,.5); R=eixo(v,(0,-1,0)); q=int(3.2/np.linalg.norm(v)*1.0) or 1
            b=rng.choice((0,0,1,2)); ps.append(P(f'jt{n}',tuple(pos(t)+[x,0,0]),euler(R),[C(-l/2,-1,-(l-1)/2,l,5,l-1,f'liq{n%4}'),C(-l/2+1+b,-1,-(l+1)/2,max(2,l-3),5,l+1,f'liq{(n+1)%4}')]))
            if n%3==1:                             # pedaços que se soltam do jato
                a=rng.uniform(0,6.28); r=l/2+rng.uniform(1.5,4); ps.append(P(f'pg{n}',tuple(pos(t)+[r*math.cos(a),r*math.sin(a),0]),(rng.uniform(0,90),rng.uniform(0,90),0),[C(-1,-1,-1,*((2,2,2,'bolha') if n%2 else (1,5,2,'folha')))]))
            n+=1; t+=3.4/np.linalg.norm(v)
        if t1>.93:                                 # respingo onde cai
            for j in range(16): a=j*.393; r=rng.uniform(7,17); s=rng.randrange(2,4); ps.append(P(f'rs{j}',(r*math.cos(a),23-rng.uniform(1,10),-ALCANCE*16+r*math.sin(a)),(rng.uniform(0,90),a*57,0),[C(-1,-1,-1,s,s,s,('liq0','liq1','bolha','liq2')[j%4])]))
    if e['poca']>0:
        k=e['poca']; ps.append(P('poca',(0,23.2,-ALCANCE*16),(0,0,0),[dict(C(-24,0,-24,48,1,48,'poca'),k=(k,1,k))]))
        if k>.8:
            for j,(x,z) in enumerate(((-13,6),(9,-12),(14,9),(-6,-15),(3,14))): ps.append(P(f'bp{j}',(x,22.4,-ALCANCE*16+z),(0,j*31,0),[C(-1,0,-1,2+j%2,1,2+j%2,'bolha')] if j%2 else [C(-3,0,-1,6,1,2,'folha')]))
    if e['boca']>.1 and not (e['jato'] and e['jato'][0]<.05):   # o que pinga do queixo
        ps.append(P('pingo',tuple(boca+[1.5,1.8,2.2]),(0,0,0),[C(-1.5,0,-1,3,5,1,'liq1'),C(-4,0,-1,2,3,1,'liq2')]))
    if gente: ps.append(jogador())
    m=dict(tam=(256,256),p=[P('cena',(0,0,desloca),(0,0,0),[],ps)]); return monta('vomito',m)
_qs=lambda ps:gerar.quads(_uv(ps))
def _uv(ps):
    for c in gerar.caixas(ps): c.setdefault('uv',(0,0))
    return ps
FASES=[('1. Aviso: estufa',st(inc=-15,cab=-10,inf=1,boch=1,bracos=.55)),('2. Joga o corpo e abre a boca',st(inc=18,cab=-4,inf=.5,boch=.4,boca=.8,bracos=1,passo=.6)),
       ('3. Jato',st(inc=15,cab=-12,inf=.0,boca=1,jato=(0,1),poca=.55,bracos=1,passo=.6)),('4. Poça, barriga murcha',st(inc=8,cab=10,inf=-.9,boca=.45,poca=1,bracos=0,passo=.2))]
if __name__=='__main__':
    def comum_(y,E): i,_=desenho.foto(desenho.pc((0,0,0),(0,0,0),1,desenho.m('drowned','zombie/drowned'),desenho.m('drowned#outer','zombie/drowned_outer_layer')),y,esc=E,L=1200,pitch=10); return i,(abs(i-FUNDO).max(-1)>1)
    L_=lambda ims,ls:(ims,ls,int(max(np.ptp(np.where(k)[0]) for _,k in ims))+82)
    if 'gif' not in sys.argv:
        salva(AQUI+'/afogado-inchado-final.png',[L_([x for y in ys for x in(comum_(y,8),foto(BASE,y,8,1200))],[z for l in ls for z in('comum',l)]) for ys,ls in(((0,35),('frente','3/4')),((90,205),('lado','costas')))])
        cs=[(l,cena(e)) for l,e in FASES]
        salva(AQUI+'/afogado-vomito.png',[L_([foto(c,90,6,1300,pitch=6),foto(c,42,6,1300,pitch=14)],[l,'3/4']) for l,c in cs])
    else:
        nada=st(); av,ab,ja,po=(e for _,e in FASES); Q=[]
        mix=lambda a,b,v:{k:(a[k]+(b[k]-a[k])*v if k!='jato' else None) for k in a}; sua=lambda v:v*v*(3-2*v)
        for a,b,n in((nada,nada,3),(nada,av,7),(av,av,4),(av,ab,3)): Q+=[mix(a,b,sua((i+1)/n)) for i in range(n)]
        for i in range(5): Q.append(dict(mix(ab,ja,(i+1)/5),jato=(0,(i+1)/5),poca=.12*i/4))
        for i in range(10): Q.append(dict(mix(ja,ja,0),jato=(0,1+(i%2)*.001),poca=.12+.75*(i+1)/10,inf=-.6*(i+1)/10,cab=-12+(i%2)*2))
        for i in range(4): Q.append(dict(mix(dict(ja,inf=-.6),po,(i+1)/4),jato=((i+1)/4.2,1),poca=.87+.13*(i+1)/4))
        Q+=[po]*8+[dict(mix(po,nada,sua((i+1)/6)),poca=1-.9*(i+1)/6) for i in range(6)]
        import tempfile,subprocess; tmp=tempfile.mkdtemp(); fs=[]
        for i,e in enumerate(Q):
            im,_=foto(cena(e),62,5,900,pitch=10); fs.append(f'{tmp}/{i:03}.png'); desenho.png(fs[-1],im[235:595,60:840])
        subprocess.run(['nice','convert','-delay','9','-loop','0',*fs,'-layers','optimize',AQUI+'/afogado-vomito.gif'],check=True); subprocess.run(['rm','-rf',tmp])
