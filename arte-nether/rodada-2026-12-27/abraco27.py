"""Abraço do Ghast Mutante, grau 3 (27/12/2026). Os tentáculos seguem uma curva no espaço, com juntas curtas, e as ventosas olham para o jogador."""
from ghastventosas27 import *
from equipamento27 import caixas_mundo,cruza
U=lambda v: v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
CAC=[(7,g) for g in(8,8,7,7,6,6,6,5,5,5,5,5,5,5)]+[(6,'p1'),(6,'p2')]; AJU=[(5.5,g) for g in(6,6,5,5,4,4,3,3)]; CHAO=80.
def spline(P,n=30):      # Catmull-Rom centrípeta simples
    P=np.array(P,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]; t=np.linspace(0,1,n,endpoint=False)[:,None]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+[P[-2:-1]])
def amostra(C,T,n=160):      # curva com n pontos espalhados por comprimento, até T (segue reta se acabar antes)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
    if s[-1]<T: C=np.vstack([C,C[-1]+U(C[-1]-C[-4])*(T-s[-1]+1)]); s=np.r_[s,T+1]
    q=np.linspace(0,T,n); return np.stack([np.interp(q,s,C[:,k]) for k in range(3)],1)
def antigo(i,t,ataca):      # curva e lado das ventosas do tentáculo já aprovado, para o repouso ficar igual
    q=[p for p in ghast_v(3,t,ataca)[0]['f'] if p['n']=='t%d'%i][0]; J=[]; N_=[]; R=rot(q['r']); o=np.array(q['p'],float); p=q['f'][0]
    comp=[l for l,_ in LONGO] if i in LADO else [12,12,11,9]; k=0
    while True:
        R=R@rot(p['r']); J.append(o.copy()); N_.append(R[:,2]); o=o+R[:,1]*(comp[k]+(3 if k==len(comp)-1 and i in LADO else 0)); k+=1
        if k==len(comp): J.append(o); N_.append(R[:,2]); break
        p=p['f'][0]
    return np.array(J),np.array(N_)
TOT=lambda i: 112. if i in LADO else 44.
def repouso(i,t,ataca):
    J,N_=antigo(i,t,ataca); C=spline(J); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; j=s[::30][:len(J)]; q=np.linspace(0,TOT(i),160); return amostra(C,TOT(i)),np.stack([np.interp(q,j,N_[:,k]) for k in range(3)],1)
def vb(x,y,s,g): return bolha(x,y,s,g,'tras')
def peca_(l,g,i,ini):
    if g=='p1': return [K(gT,9,7,4,0,-.6,0)]+[bolha_l(x,y,'tras') for y in(.2,3.4) for x in(-2.3,2.3)]
    if g=='p2': return [K(gT,9,6,4,0,-.4,0),K(gT,5,3,3,0,5.2,0)]+[bolha_l(x,.8,'tras') for x in(-2.3,2.3)]+[bolha_l(x,3.6,'tras',2) for x in(-2,2)]+[bolha_l(0,6,'tras',2)]
    e=4 if i==0 else 0; k=cx_(g,int(np.ceil(l))+g//2+e,-1-e if i==0 else -g*.15); s=tam(g)
    if s==1: return [pinta_v(k,[((g-1)//2,2,1),((g-1)//2,5,1)],'tras')]
    return [k]+[vb(x,y,s,g) for y in((.5,4) if s==3 else (.8,4.2)) for x in((0,g-s))]
def corrente(n,C,Nn,segs):
    """encadeia os gomos sobre a curva C (com o lado Nn das ventosas em cada ponto). Devolve a peça e as dobras entre gomos"""
    q=C[0].copy(); k=0.; pts=[q]; ns=[]
    for l,_ in segs:
        d=np.linalg.norm(C-q,axis=1); ix=[j for j in range(int(k),len(C)) if d[j]>=l]
        if ix: j=ix[0]; a=C[j-1] if j else C[0]; b=C[j]; lo,hi=0.,1.
        else: j=len(C)-1; a=C[-1]; b=C[-1]+U(C[-1]-C[-3])*l*2; lo,hi=0.,1.
        for _ in range(20): m=(lo+hi)/2; lo,hi=(m,hi) if np.linalg.norm(a+(b-a)*m-q)<l else (lo,m)
        q=a+(b-a)*hi; ns.append(U(Nn[int(min(j,len(C)-1)*.5+k*.5)])); k=j-1 if j else 0; pts.append(q)
    R0=np.eye(3); Rs=[]; ant=None
    for i in range(len(segs)):
        y=U(pts[i+1]-pts[i]); z=ns[i]-y*(ns[i]@y)
        if ant is not None: w=ant-y*(ant@y); z=U(z)*min(1,np.linalg.norm(z)*2)+.35*U(w)
        z=U(z); ant=z; Rs.append(np.stack([np.cross(y,z),y,z],1))
    p=None; dob=[np.degrees(np.arccos(np.clip(Rs[i][:,1]@Rs[i+1][:,1],-1,1))) for i in range(len(segs)-1)]
    for i in reversed(range(len(segs))): p=P('%s_%d'%(n,i),tuple(pts[0]) if i==0 else (0,segs[i-1][0],0),(Rs[i-1].T@Rs[i]) if i else Rs[0],peca_(*segs[i],i,0),[p] if p else [])
    return p,dob
def ghast_l(t=0,ataca=0.,inc=None,curvas=None,dy=0):
    """o grau 3 com juntas curtas nos 4 tentáculos da frente. curvas: {i: (C, N)} no espaço da cabeça"""
    g=ghast_v(3,t,ataca)[0]; c=dict(g); dobras={}
    if inc is not None: c['r']=(inc,0,0)
    c['p']=(c['p'][0],c['p'][1]+dy,c['p'][2]); f=[]
    for p in g['f']:
        i={'t0':0,'t1':1,'t9':9,'t10':10}.get(p['n'])
        if i is None: f.append(p); continue
        C,Nn=repouso(i,t,ataca) if curvas is None else curvas[i]; q,d=corrente('t%d'%i,C,Nn,CAC if i in LADO else AJU); dobras[i]=d; f.append(q)
    c['f']=f; return [c],dobras
# ---------------------------------------------------------------- poses do abraço (lado direito do desenho, x>0; o outro é espelhado)
Rz=lambda i: (np.array(raiz(i)) if i in LADO else np.array([p for p in ghast_v(3)[0]['f'] if p['n']=='t%d'%i][0]['p'],float))
JC=np.array([0,CHAO-6.,-44.]); JH=np.array([0,14.5,-25.])      # centro do jogador no chão (mundo) e abraçado (espaço da cabeça)
ABRE=[(25,2,-28),(43,-8,-36),(62,-8,-44),(78,4,-52),(88,22,-58),(90,42,-60),(84,60,-60)]
MEIO=[(24,12,-30),(39,27,-42),(46,46,-54),(42,62,-65),(28,72,-71),(12,75,-70),(-2,74,-63)]
def laco(d):  # d: quanto para fora passa este tentáculo (0 = encostado nas costas do jogador)
    z=-50.2-d; return [(20,20,-26),(26,38,-34),(25,56,-43),(16,69,z-2.5),(7,74.5,z-.8),(0,74.5,z),(-8,72,z+(1 if d==0 else -.5)),(-15,67,z+(4 if d==0 else -1))]
def abraco_(d,r=0): z=-30.8-d-1.6*r; return [(25+4*r,12,-20),(34+6*r,25+r,-24-2*r),(30+5*r,38+3*r,-28.5-d*.5-2*r),(17+3*r,39+3*r,-31-d*.8-2*r),(7,31+r,z-1),(0,23.5,z),(-8,17.5,z+.4),(-18,13.5,z+1.2)]
JOGA=[(26,2,-30),(42,-8,-42),(56,-22,-50),(64,-40,-52),(66,-58,-48),(62,-76,-42)]
AJ_ABRE=[(27,10,-17),(38,16,-22),(46,27,-26),(48,38,-28)]; AJ_AB=[(19,17,-9),(18,27,-12),(15,34,-18),(9,34,-25),(3,29,-28)]; AJ_ES=[(24,14,-13),(25,24,-16),(23,34,-19),(19,42,-22)]
def curva(i,pts,esp): r=Rz(i); m=np.array([-1 if r[0]<0 else 1,1,1]); return amostra(spline(np.vstack([r,np.array(pts,float)*m])),TOT(i))
sm=lambda u:u*u*(3-2*u)
FASES=[('Espera',6),('Abre, aviso',12),('Segura aberto',5),('Fecha por trás',12),('Ergue',14),('Aperta',24),('Abre e joga',10),('No alto',16),('Volta',6)]
def mistura(*cw):      # mistura as direções, não as posições: o comprimento não muda e a ponta não dobra
    T=U(sum(w*U(np.diff(C,axis=0)) for C,w in cw)); L=np.linalg.norm(np.diff(cw[0][0],axis=0),axis=1).mean(); return cw[0][0][0]+np.vstack([[0,0,0],np.cumsum(T*L,0)])
def alisa(C,i,g=7.):
    m=np.exp(-.5*(np.arange(-20,21)/g)**2); m/=m.sum(); P=np.vstack([2*C[0]-C[20:0:-1],C,2*C[-1]-C[-2:-22:-1]]); return amostra(np.stack([np.convolve(P[:,k],m,'valid') for k in range(3)],1),TOT(i))
N_Q=sum(k for _,k in FASES)
def cena():
    """uma lista por quadro: (fase, ghast, jogador, dobras, posição do olho do jogador)"""
    fr=[]; I=(0,1,9,10)
    for n,k in FASES:
        for j in range(k):
            u=(j+1)/k; s=sm(u); q=len(fr); t=q/N_Q; ga=dict(zip([f for f,_ in FASES],(0,s,1,1,1,1,1-s*.3,.7*(1-s),0)))[n]
            inc={'Espera':0,'Abre, aviso':-7*s,'Segura aberto':-7,'Fecha por trás':-7+16*s,'Ergue':9,'Aperta':9,'Abre e joga':9-17*s,'No alto':-8+8*s,'Volta':0}[n]; pulso=(1-np.cos(2*np.pi*3*u))/2 if n=='Aperta' else 0
            if n=='Aperta': inc+=2*pulso
            cy=1.5*np.sin(2*np.pi*t); Rc=rot((inc,0,0)); par=lambda W:(W-np.array([0,cy,0]))@Rc; mun=lambda C_:C_@Rc.T+np.array([0,cy,0]); rep={i:repouso(i,t,0) for i in I}
            folga=lambda v:np.array([0,0,-1.5*v])
            H=mun(JH[None])[0]; quem=JC.copy(); su=0; gir=0
            if n in('Fecha por trás',): su=sm(max(0,(u-.6)/.4))
            if n=='Ergue': quem=JC+(H-JC)*s+np.array([0,0,-11*np.sin(np.pi*s)]); su=1
            if n=='Aperta': quem=mun((JH+np.array([0,-.3*pulso,.5*pulso]))[None])[0]; su=1-.25*pulso; gir=4*np.sin(2*np.pi*3*u)
            if n in('Abre e joga','No alto'):
                H0=np.array([0,14.5*np.cos(np.radians(9))+25*np.sin(np.radians(9)),-25*np.cos(np.radians(9))+14.5*np.sin(np.radians(9))]); T_=(j+1+(0 if n=='Abre e joga' else 10)); v=T_/26; quem=H0+(JC-H0)*np.array([0,0,min(1,v*1.0)])+np.array([0,(JC-H0)[1]*v*v-330*v*(1-v),0]); su=1; gir=-200*v if v<1 else 0; gir=0 if v>=.98 else gir*.15
            cur={}
            for i in I:
                L_=i in LADO; esp=1; dd=0 if Rz(i)[0]>0 else 7.6; R0,N0=rep[i]
                A_=curva(i,ABRE if L_ else AJ_ABRE,1); Ab=curva(i,abraco_(dd,1) if L_ else AJ_AB,1); rel=1-pulso if n=='Aperta' else 1
                peso=np.clip((np.linspace(0,1,160)-.35)/.3,0,1)[:,None]
                foco=par(quem[None])[0]; w=1.
                if n=='Espera' or n=='Volta': C=R0; w=0
                elif n=='Abre, aviso': C=mistura((R0,1-s),(A_,s)); w=s
                elif n=='Segura aberto': C=A_+np.linspace(0,1,160)[:,None]*np.array([(1 if Rz(i)[0]>0 else -1)*2.5*np.sin(np.pi*u),-2*np.sin(np.pi*u),0])
                elif n=='Fecha por trás':
                    if L_:
                        v=np.clip(u*1.12-(0 if dd==0 else .12),0,1); M_=par(curva(i,MEIO,1)); M_[0:1]=Rz(i); La=par(curva(i,laco(dd),1)); a=1-(1-v)**2*(1+2*v) if 0 else sm(v); C=(1-a)**2*A_+2*a*(1-a)*(2*M_-.5*A_-.5*La)+a*a*La+(peso*np.array([0,0,-9*np.sin(np.pi*a)]) if dd else 0)
                    else: C=A_*(1-s)+curva(i,AJ_ES,1)*s
                elif n=='Ergue': La=par(curva(i,laco(dd),1)) if L_ else curva(i,AJ_ES,1); sj=s if L_ else sm(max(0,(u-.45)/.55)); C=La*(1-sj)+Ab*sj+(peso*(np.array([0,0,-11*np.sin(np.pi*s)])@Rc) if L_ else 0)
                elif n=='Aperta': C=curva(i,abraco_(dd,rel),1) if L_ else Ab+peso*np.array([0,1.2*rel,-.6*rel])
                elif n=='Abre e joga': Jg=curva(i,JOGA if L_ else AJ_ABRE,1); Ae=A_; C=mistura((Ab,(1-s)**2),(Ae,2.6*s*(1-s)),(Jg,s*s))+(peso*np.array([0,0,-(12 if dd else 3)*np.sin(np.pi*s)]) if L_ else 0)
                else: Jg=curva(i,JOGA if L_ else AJ_ABRE,1); a=sm(min(1,u/.55)); b=sm(max(0,(u-.4)/.6)); C=mistura((Jg,(1-a)*(1-b)),(A_,a*(1-b)),(R0,b)); w=1-b
                C=C+(Rz(i)-C[0])*np.clip(1-np.linspace(0,1,160)*6,0,1)[:,None]; C=alisa(C,i,3 if n in('Espera','Volta') else 7) if n not in('Espera','Volta') and not(n=='No alto' and u==1) else C; C=C+(Rz(i)-C[0]); Nf=U(foco-C); cur[i]=(C,U(N0)*(1-w)+Nf*w)
            g,d=ghast_l(t,ga,inc,cur); pes=quem+np.array([0,6.,0]); st=steve(quem-np.array([0,12*S_,0])+np.array([0,2*S_,0]),(gir if n!='Aperta' else 0,180,gir if n=='Aperta' else 0),su); fr.append((n,g,st,d,quem-np.array([0,4.2,0])))
    return fr
# ---------------------------------------------------------------- câmera em perspectiva
def persp(ps,olho,alvo,L=(420,420),campo=80,cima=(0,-1,0)):
    f=U(np.array(alvo,float)-olho); d=U(np.cross(f,-np.array(cima,float)))*-1; b=np.cross(f,d); b=b if b[1]>0 else -b; W,H=L; k=W/2/np.tan(np.radians(campo/2)); yy,xx=np.mgrid[0:H,0:W]; D=f+((xx+.5-W/2)/k)[...,None]*d+((yy+.5-H/2)/k)[...,None]*b; img=np.zeros((H,W,3))+FUNDO; zb=np.full((H,W),1e9)
    for o,a,b_,(tu,tv,tw,th),T,lz in quads(ps):
        n=np.cross(a,b_); nn=np.linalg.norm(n)
        if nn<1e-9: continue
        n=n/nn; V_=np.array([o,o+a,o+a+b_,o+b_])-olho; z=V_@f
        if z.max()<=.3: continue
        if z.min()>.3: x=V_@d/z*k+W/2; y=V_@b/z*k+H/2; x0,x1,y0,y1=[int(v) for v in(np.clip(np.floor(x.min()),0,W),np.clip(np.ceil(x.max()),0,W),np.clip(np.floor(y.min()),0,H),np.clip(np.ceil(y.max()),0,H))]
        else: x0,y0,x1,y1=0,0,W,H
        if x1<=x0 or y1<=y0: continue
        Q=D[y0:y1,x0:x1]; den=Q@n; den=np.where(abs(den)<1e-9,1e-9,den); t=((o-olho)@n)/den; h=Q*t[...,None]-(o-olho); aa,bb,ab=a@a,b_@b_,a@b_; ha,hb=h@a,h@b_; dt=aa*bb-ab*ab; s=(ha*bb-hb*ab)/dt; r=(hb*aa-ha*ab)/dt
        tx=T[np.clip(np.floor(tv+np.clip(r,0,.9999)*th).astype(int),0,T.shape[0]-1),np.clip(np.floor(tu+np.clip(s,0,.9999)*tw+(-1e-6 if tw<0 else 0)).astype(int),0,T.shape[1]-1)]
        ok=(t>.3)&(s>=0)&(s<1)&(r>=0)&(r<1)&(tx[...,3]>100)&(t<zb[y0:y1,x0:x1]-1e-6); luz=.72+.42*abs(n@np.array([.35,-.75,-.55])); luz=max(luz,.9) if lz else luz
        img[y0:y1,x0:x1][ok]=np.clip(tx[...,:3]*luz,0,255)[ok]; zb[y0:y1,x0:x1][ok]=t[ok]
    return Image.fromarray(img.astype(np.uint8))
from base27 import K as _K_
def chao_(): 
    c=lambda a:(lambda f,w,h:np.array([[cor(a if (x+y)%2 else '#5b3434') for x in range(w)] for y in range(h)])); return [P('chao',(0,CHAO,0),(0,0,0),[dict(K(c('#6a3d3c'),24,1,24,0,0,-10),p=(-120,0,-130),t=(240,.5,240))])]
def medidas(fr,passo=4):
    r={}
    for q in range(0,len(fr)):
        n,g,st,d,_=fr[q]; r.setdefault(n,dict(dobra=0,jog=0,rosto=0,cruz=0)); e=r[n]; e['dobra']=max(e['dobra'],round(max(max(v) for v in d.values())))
        if q%2: continue
        ps=g+[st]; lon=lambda a:any('/t%d_0'%i in a for i in(0,10,1,9)); longe=lambda a:any(('/t%d_%d/'%(i,j) in a+'/' ) for i in(0,10,1,9) for j in(2,)); cab=lambda a:a=='/c'
        e['jog']=max(e['jog'],round(cruza(ps,lambda a:'/st' in a,lon,.4),2)); e['rosto']=max(e['rosto'],round(cruza(ps,longe,cab,1.),1)); e['cruz']=max(e['cruz'],round(cruza(ps,lambda a:'/t0_0/' in a+'/',lambda a:'/t10_0/' in a+'/',1.),1)); e['ajuda']=max(e.get('ajuda',0),round(cruza(ps,lambda a:'/t9_0/t9_1/' in a or '/t1_0/t1_1/' in a,lambda a:'/t0_0/t0_1/' in a or '/t10_0/t10_1/' in a,1.),1))
    return r
def limpa(im,t): d=ImageDraw.Draw(im); G.texto(d,(8,6),t,15,(255,255,255),False); return im
def vistas(f,L=(400,400)):
    n,g,st,_,olho=f; o=steve((66,CHAO-24*S_,-92),(0,60,0),0); o['n']='outro'; tudo=g+[st,o]+chao_(); cen=np.array([0,14,-20.])
    A=limpa(persp(tudo,np.array([0,36,-265.]),(0,12,-20),L,52),'De frente'); B_=limpa(persp(tudo,np.array([-250,40,-40.]),(0,12,-30),L,48),'De lado'); C=limpa(persp(tudo,np.array([170,52,-240.]),(5,12,-25),L,46),'Três quartos, de longe'); D=limpa(persp([p for p in tudo if p['n']!='st'],olho,(0,3,-12),L,100),'Visão de quem é agarrado'); return [A,B_,C,D]
if __name__=='__main__':
    import sys
    fr=cena(); print({n:v for n,v in medidas(fr).items()}); print('caixas',conta(fr[0][1]),'antes',conta(ghast_v(3)))
    ini={}
    for i,q in enumerate(fr): ini.setdefault(q[0],i)
    ch=[(0,'1. Espera'),(16,'2. Abre os braços: aviso'),(28,'3. Fecha em arco'),(34,'4. Cruza por trás: PRESO'),(41,'5. Ergue'),(48,'6. Abraço, abaixo do rosto'),(52,'7. Aperta, 3 vezes'),(75,'8. Abre e joga: SOLTO'),(84,'9. Jogador no alto')]; print(ini)
    L=(330,330); m=6; im=Image.new('RGB',(len(ch)*(L[0]+m)+m,40+4*(L[1]+m)),G.ESC)
    for a,(i,n) in enumerate(ch):
        G.texto(ImageDraw.Draw(im),(m+a*(L[0]+m),10),n+'  (q. %d)'%i,16,(255,210,90)); [im.paste(v,(m+a*(L[0]+m),40+b*(L[1]+m))) for b,v in enumerate(vistas(fr[i],L))]
    im.save(f'{AQUI}/ghast-abraco.png'); L=(390,400); Q=[]
    for i,f in enumerate(fr):
        im=Image.new('RGB',(4*(L[0]+4)+4,L[1]+34),G.ESC); [im.paste(v,(4+b*(L[0]+4),30)) for b,v in enumerate(vistas(f,L))]; G.texto(ImageDraw.Draw(im),(8,6),f[0]+('   PRESO' if ini['Ergue']<=i<ini['Abre e joga'] else ''),17,(255,210,90)); Q.append(im)
    pal=Image.new('RGB',(Q[0].width,Q[0].height*4)); [pal.paste(Q[k],(0,j*Q[0].height)) for j,k in enumerate((10,48,80,99))]; pal=pal.quantize(128,dither=0); q=[x.quantize(palette=pal,dither=0) for x in Q]; q[0].save(f'{AQUI}/ghast-abraco.gif',save_all=True,append_images=q[1:],duration=70,loop=0)
    J=[Q[k].resize((Q[k].width//2,Q[k].height//2)) for k in range(len(Q))]; w,h=J[0].size
    for z in range(3):
        c=Image.new('RGB',(3*w,12*h)); [c.paste(j,(a%3*w,a//3*h)) for a,j in enumerate(J[z*36:z*36+36])]; c.save(os.environ.get('X','/tmp')+f'/todos{z}.png')
