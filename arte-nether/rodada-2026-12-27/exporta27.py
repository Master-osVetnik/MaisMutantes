"""Exporta os mutantes do Nether aprovados para ../pronto (JSON na convenção do Minecraft) e prova a exportação redesenhando a partir do JSON.
Uso: python exporta27.py exporta | prova. Nenhum pixel do Minecraft é gravado: as peles montadas com pixels dele viram receitas (de onde ler cada cor)."""
import sys,json; MODO=sys.argv[1:]; sys.argv=sys.argv[:1]
from base27 import *
import nether2
SAI=os.path.normpath(os.path.join(AQUI,'..','pronto'))
# ---------------- pedra das armas: a aprovada usava pixels da pedra-negra dourada do jogo; esta é nossa, com as mesmas cores no geral
def pedra_nossa():
    g=np.random.default_rng(41); a=np.zeros((16,16,4)); T=['#3b3440','#2f2a35','#262029','#1b171e']; r=g.random((16,16)); r=(r+np.roll(r,1,1)*.7+np.roll(r,1,0)*.4)/2.1
    for y in range(16):
        for x in range(16): a[y,x]=cor(T[int(np.clip(r[y,x]*5.2-.6,0,3))])
    for x,y,c in((2,1,0),(3,1,1),(3,2,2),(9,3,1),(10,3,0),(13,6,2),(14,6,1),(5,7,1),(5,8,0),(6,8,2),(11,10,0),(12,10,1),(12,11,2),(1,12,1),(2,12,2),(7,13,0),(8,13,1),(15,14,1),(10,15,2)): a[y,x]=cor(['#e8a52b','#a85f16','#5e3512'][c])
    return a
VERDADE=TX['gilded_blackstone']; TX['gilded_blackstone']=pedra_nossa()
import machadoes27 as H, martelao27 as T
TX['gilded_blackstone']=VERDADE
import refeitos27, equipamento27 as EQ, abraco27 as AB
import modelos27 as M, piglin27 as PG, ghast27 as Z, gerar27 as G, nether5, itens27, cajado27
def meio():   # Esqueleto Wither mago, cajado A (meio3.py), com as texturas separadas nos dois arquivos do jogo
    s=open(f'{AQUI}/../meio3.py').read(); ini=s.index('# peça: canto'); fim=s.index('def quads('); from modelos import P as P_; d=dict(P=P_,np=np); exec(s[ini:fim],d)
    def cv(p):
        c=[dict(tx='wither_skeleton' if k['uv'][1]<32 else 'wither',uv=(k['uv'][0],k['uv'][1]%32 if k['uv'][1]<32 else k['uv'][1]-32),t0=k['t0'],p=k['p'],t=k['t'],esp=False) for k in p['c']]; return dict(p,c=c,f=[cv(q) for q in p['f']])
    return lambda atq=False:[cv(p) for p in d['mago']('caveira',atq)]
MAGO=meio()
MC={}      # nome curto -> caminho no Minecraft
for n in 'ghast/ghast ghast/ghast_shooting slime/magmacube strider/strider piglin/piglin piglin/piglin_brute piglin/zombified_piglin hoglin/hoglin hoglin/zoglin blaze wither/wither skeleton/wither_skeleton'.split(): MC[n.split('/')[-1]]='minecraft:textures/entity/'+n+'.png'
for n in 'fire_0 soul_fire_0 lava_still magma shroomlight basalt_side blackstone chain warped_stem warped_wart_block warped_nylium netherrack nether_bricks bone_block_side gilded_blackstone twisting_vines_plant warped_fungus warped_roots nether_sprouts'.split(): MC[n]='minecraft:textures/block/'+n+'.png'
for n in 'golden_sword golden_axe'.split(): MC[n]='minecraft:textures/item/'+n+'.png'
for n in 'gold_layer_1 gold_layer_2 netherite_layer_1'.split(): MC[n]='minecraft:textures/models/armor/'+n+'.png'
FIG=dict(meia_lua=H.PARES['a'][0],duplo=H.PARES['c'][0],gancho=H.PARES['c'][1],martelao=T.LONGO,facao=PG.ESP['a'],presa=PG.ESP['b'])
r4=lambda v:[round(float(q),4)+0. for q in v]
def euler(r):
    if not isinstance(r,np.ndarray): return [float(q) for q in r]
    return [float(np.degrees(q)) for q in(np.arctan2(r[2,1],r[2,2]),-np.arcsin(np.clip(r[2,0],-1,1)),np.arctan2(r[1,0],r[0,0]))]
def percorre(ps,pai=''):
    v={}
    for p in ps:
        n=p['n']; v[n]=v.get(n,0)+1; c=(pai+'/' if pai else '')+n+('_%d'%v[n] if v[n]>1 else ''); yield c,pai or None,p; yield from percorre(p['f'],c)
def dims(k):
    w=h=d=None
    for f,a in k['fs'].items():
        H_,W_=a.shape[:2]
        if f in('frente','tras'): w,h=W_,H_
        elif f in('dir','esq'): d,h=W_,H_
        else: w,d=W_,H_
    return w or 1,h or 1,d or 1
class Pele:   # atlas das caixas com pele montada; cada caixa no desenho de caixa padrão do Minecraft
    def __init__(s,n,L=128): s.n=n; s.L=L; s.itens={}
    def poe(s,ks):   # ks: a mesma caixa em cada variante (calmo, atacando)
        d=dims(ks[0]); ch=(d,tuple(k['fs'][f].tobytes() if f in k['fs'] else b'' for k in ks for f in FC)); s.itens.setdefault(ch,(d,ks)); return ch
    def monta(s):
        s.uv={}; x=y=h=0
        while max(2*(d[0]+d[2]) for d,_ in s.itens.values())>s.L: s.L*=2
        for ch,(d,ks) in sorted(s.itens.items(),key=lambda i:-(i[1][0][1]+i[1][0][2])):
            w_,h_=2*(d[0]+d[2]),d[1]+d[2]
            if x+w_>s.L: x=0; y+=h; h=0
            s.uv[ch]=(x,y); x+=w_; h=max(h,h_)
        s.A=2**int(np.ceil(np.log2(y+h))); n=len(next(iter(s.itens.values()))[1]); s.img=[np.zeros((s.A,s.L,4)) for _ in range(n)]
        for ch,(d,ks) in s.itens.items():
            for i,k in enumerate(ks):
                for f,a in k['fs'].items(): u,v,w,hh=ret(f,*s.uv[ch],*d); assert a.shape[:2]==(hh,w),(f,a.shape,d); s.img[i][v:v+hh,u:u+w]=a
def ret(f,u,v,w,h,d): return {'dir':(u,v+d,d,h),'frente':(u+d,v+d,w,h),'esq':(u+d+w,v+d,d,h),'tras':(u+2*d+w,v+d,w,h),'cima':(u+d,v,w,d),'baixo':(u+d+w,v,w,d)}[f]
def e_voxel(p): return len(p['c'])>40 and all('fs' in k and k['t'][1:]==(1,1) for k in p['c'])
def figura_de(p):
    for n,(a,g) in ((n,f[:2]) for n,f in FIG.items()):
        q=[]; N_=len(a); cx,cy=dict(martelao=(None,None),facao=(3,12),presa=(3,12)).get(n,(10,21))
        for k in p['c']:
            if n=='martelao': u0=9; x=u0/2**.5-1-k['p'][2]; y=k['p'][1]+N_-u0/2**.5
            else: x=cx-.5-k['p'][2]; y=k['p'][1]+cy+.5
            x,y=round(x),round(y); r,c=N_-1-x,N_-1-y; f=next(iter(k['fs'].values()))[0,0]
            if not(0<=r<N_ and 0<=c<N_) or abs(a[r,c]-f).max()>.01 or abs(g[r,c]-k['t'][0])>.01: break
            q.append(r4(k['p'])+[round(float(k['t'][0]),3),c,r])
        else: return n,q
    raise SystemExit('figura não reconhecida em '+p['n'])
ARMAS={}
def converte(nome,variantes):
    """variantes: a mesma árvore com texturas diferentes. Devolve o dicionário do modelo e a pele"""
    arv=[list(percorre(v)) for v in variantes]; pele=Pele(nome); partes=[]; pend=[]
    for tr in zip(*arv):
        c,pai,p=tr[0]; assert all(t[0]==c for t in tr); o=dict(nome=c,pai=pai,pivo=r4(p['p']),rotacao=r4(euler(p['r'])))
        if p.get('s',1)!=1: o['escala']=round(float(p['s']),5)
        px=[k for k in p['c'] if k.get('px')]
        if px: k=px[0]; e=k['t'][0]; o['item_do_minecraft']=dict(item='minecraft:'+k['tx'],textura=MC[k['tx']],tamanho_do_pixel=round(e,4),pixel_do_cabo=r4((k['uv'][0]+1+k['p'][2]/e,k['uv'][1]-k['p'][1]/e)))
        elif p.get('figura'): o['arma']=p['figura']
        elif e_voxel(p): n,q=figura_de(p); ARMAS[n]=q; o['arma']=n
        else:
            cx=[]; fx=[]
            for i,k in enumerate(p['c']):
                if 'fs' in k: d=dims(k); g=[(a-b)/2 for a,b in zip(k['t'],d)]; b=dict(canto=r4(np.array(k['p'])+g),tamanho=list(d),crescer=r4(g),textura='pele'); b.update(brilha=True) if k['luz'] else 0; pend.append((b,pele.poe([t[2]['c'][i] for t in tr]))); cx.append(b)
                elif 'face' in k or k.get('bl'):
                    w,h,d=k['t']; fs={}
                    for f,A,B_ in(('frente',w,h),('tras',w,h),('dir',d,h),('esq',d,h),('cima',w,d),('baixo',w,d)):
                        if A*B_>0: fs[f]=list(k['face']) if 'face' in k else [0,0,max(1,min(16,round(A))),max(1,min(16,round(B_)))]
                    b=dict(canto=r4(k['p']),tamanho=r4(k['t']),textura=MC[k['tx']],uv_por_face=fs); b.update(brilha=True) if k['tx'] in N2.BRILHA else 0; fx.append(b)
                else: d=k['t0']; g=[(a-b)/2 for a,b in zip(k['t'],d)]; b=dict(canto=r4(np.array(k['p'])+g),tamanho=list(d),crescer=r4(g),uv=list(k['uv']),textura=MC[k['tx']]); b.update(espelhada=True) if k.get('esp') else 0; b.update(brilha=True) if k['tx'] in N2.BRILHA else 0; cx.append(b)
            if cx: o['caixas']=cx
            if fx: o['blocos']=fx
        partes.append(o)
    if pend:
        pele.monta()
        for b,ch in pend: b['uv']=list(pele.uv[ch])
    else: pele=None
    return partes,pele
def salva_png(a,c): Image.fromarray(np.clip(np.round(a),0,255).astype(np.uint8)).save(c)
def receita(a,fontes):
    """cada cor: #hex se é nossa; [fonte,x,y,fator] se é do Minecraft (só o endereço, nunca o pixel)"""
    onde={}
    for fat in(1,1.3):
        for i,n in enumerate(fontes):
            t=TX[n]
            for y in range(t.shape[0]):
                for x in range(t.shape[1]):
                    if t[y,x,3]>100: onde.setdefault(tuple(np.round(t[y,x,:3]*fat,2)),[i,x,y]+([fat] if fat!=1 else []))
    cs=['']; ix={}; px=[]; nossas=0; dele=0
    for l in a:
        li=[]
        for q in l:
            if q[3]<=100: li.append(0); continue
            k=tuple(np.round(q[:3],2)); ent=onde.get(k)
            if ent is None:
                assert all(abs(v-round(v))<.01 for v in k),('cor sem origem',k); ent='#%02x%02x%02x'%tuple(int(round(v)) for v in k)
            nossas+=isinstance(ent,str); dele+=not isinstance(ent,str); s=json.dumps(ent)
            if s not in ix: ix[s]=len(cs); cs.append(ent)
            li.append(ix[s])
        px.append(li)
    return dict(tamanho=[a.shape[1],a.shape[0]],fontes=[MC[n] for n in fontes],cores=cs,pixels=px),nossas,dele
FONTES=dict(piglin=['piglin','gold_layer_1','gold_layer_2'],cubo_de_magma=['magmacube'],ghast=['ghast'],barbaro=[])
PC=[(44,34),(36,-16),(36,-16),(48,6),(52,24)]
golpe=lambda q,pun=None,abre=(0,)*5:[(t,n,{**k,'par':H.PARES[q],**({'pun':p,'braco':(k['braco'][0],k['braco'][1]+a)} if pun else {})}) for (t,n,k),p,a in zip(G.GOLPE,pun or [0]*5,abre)]
_ag=[]
def abraco():
    if not _ag: _ag.extend(AB.cena())
    return dict(ms=70,poses=[q[1] for q in _ag],nomes=[[q[0],i] for i,q in enumerate(_ag) if i==0 or q[0]!=_ag[i-1][0]])
def dados_abraco():
    N0={a:b for a,b in abraco()['nomes']}; e=2.677/16
    return dict(repete=False,momentos=dict(aviso=[N0['Abre, aviso'],N0['Fecha por trás']-1],preso_no_quadro=N0['Ergue'],no_abraco_no_quadro=N0['Aperta'],apertos_nos_quadros=[N0['Aperta']+3,N0['Aperta']+11,N0['Aperta']+19],solto_no_quadro=N0['Abre e joga'],de_volta_ao_repouso=N0['Volta']),pele='atacando do quadro %d ao %d; calmo no resto'%(N0['Abre, aviso'],N0['Volta']-1),jogador=dict(explicacao='onde ficam os pés do jogador em cada quadro, em BLOCOS, a partir do ponto do modelo em y=24 (o pé da entidade): x para a esquerda do Ghast, y para cima, z para a frente dele',pes=[r4((q[2]['p'][0]*e,(24-(q[2]['p'][1]+24*q[2]['s']))*e,-q[2]['p'][2]*e)) for q in _ag]))
MB=lambda **k:M.barbaro(**k)
def seq(f,s): return dict(ms=60,poses=[f(**q) for q in G.quadros(s)],nomes=[[n,sum(x[1] for x in s[:i])] for i,(n,_,_) in enumerate(s)])
MODELOS=dict(
 barbaro_meia_lua=dict(b='Piglin Bárbaro, versão A (Meia-lua)',f=[MB(par=H.PARES['a'],pun=(20,34))],an=dict(golpe=lambda:seq(MB,golpe('a'))),src='modelos27.py barbaro()',crop=('barbaro-3-versoes.png',(14,136,628,566),20)),
 barbaro_martelao=dict(b='Piglin Bárbaro, versão B (Martelão)',f=[T.barbaro_b(**T.REP)],an=dict(golpe=lambda:seq(T.barbaro_b,T.GOLPE_B)),src='martelao27.py barbaro_b(**REP)',crop=('barbaro-3-versoes.png',(642,136,1256,566),20)),
 barbaro_duplo_gancho=dict(b='Piglin Bárbaro, versão C (Duplo e Gancho)',f=[MB(par=H.PARES['c'],pun=(44,34))],an=dict(golpe=lambda:seq(MB,golpe('c',PC,(0,22,22,14,0)))),src='modelos27.py barbaro()',crop=('barbaro-3-versoes.png',(1270,136,1884,566),20)),
 piglin_facao=dict(b='Piglin, versão A (Facão)',f=[PG.guerreiro(PG.ESP['a'])],pele='piglin',an=dict(golpe=lambda:seq(PG.guerreiro,[(t,n,{**k,'ag':PG.ESP['a']}) for t,n,k in PG.POSES])),src='piglin27.py guerreiro(ESP[a])',crop=('piglin-guerreiro.png',(368,534,708,884),35)),
 piglin_presa=dict(b='Piglin, versão B (Presa)',f=[PG.guerreiro(PG.ESP['b'])],pele='piglin',an=dict(golpe=lambda:seq(PG.guerreiro,[(t,n,{**k,'ag':PG.ESP['b']}) for t,n,k in PG.POSES])),src='piglin27.py guerreiro(ESP[b])',crop=('piglin-guerreiro.png',(368,940,708,1290),35)),
 piglin_zumbi=dict(b='Piglin Zumbi, braços trocados',f=[M.zumbi()],an=dict(espada=lambda:seq(M.zumbi,G.ESPADA),bracao=lambda:seq(M.zumbi,G.BRACAO)),src='modelos27.py zumbi()',crop=('parte1-barbaro-e-zumbi.png',(472,2003,912,2433),35)),
 esqueleto_wither=dict(b='Esqueleto Wither, cajado A',f=[MAGO()],an={},src='../meio3.py mago(caveira)',crop=('../esqueleto-wither-mago.png',(480,30,960,480),32)),
 hoglin=dict(b='Hoglin',f=[nether5.N['hoglin']],an={},src='../nether5.py N[hoglin]',crop=('../nether-chamativos-2.png',(720,20,1080,360),35)),
 zoglin=dict(b='Zoglin',f=[nether5.N['zoglin']],an={},src='../nether5.py N[zoglin]',crop=('../nether-chamativos-2.png',(720,390,1080,720),35)),
 blaze=dict(b='Blaze',f=[nether5.N['blaze']],an={},src='../nether5.py N[blaze]',crop=('../nether-chamativos-2.png',(720,740,1080,1080),35)),
 strider=dict(b='Strider',f=[nether5.N['strider']],an={},src='../nether5.py N[strider]',crop=('../nether-chamativos-1.png',(720,720,1080,1080),35)),
 cubo_de_magma=dict(b='Cubo de Magma, versão C (Punhos)',f=[M.MAG['c']],pele='cubo_de_magma',an={},blocos=5,src='modelos27.py MAG[c]',crop=('magma-3-opcoes.png',(520,1644,1000,2084),35)),
 ghast=dict(b='Ghast, variação 2 com ventosas, grau 3',f=[AB.ghast_l(0)[0],AB.ghast_l(0,1.)[0]],pele='ghast',tex=['calmo','atacando'],an=dict(balanco=lambda:dict(ms=80,poses=[AB.ghast_l(i/40)[0] for i in range(40)],nomes=[]),balanco_atacando=lambda:dict(ms=80,poses=[AB.ghast_l(i/40,1.)[0] for i in range(40)],nomes=[]),abraco=abraco),esc=2.677,src='abraco27.py ghast_l()',crop=('ghast-ventosas.png',(448,1642,868,2112),35)))
PATQ=lambda:[p for p in MAGO(True)]
def anima(d,base):
    BASE_S={c:p.get('s',1) for c,_,p in percorre(base)}; esc_=[{c:p.get('s',1) for c,_,p in percorre(q)} for q in d['poses']]
    base={c:(p['p'],euler(p['r'])) for c,_,p in percorre(base)}
    fr=[{c:(p['p'],euler(p['r'])) for c,_,p in percorre(q)} for q in d['poses']]; pt={}
    for c in fr[0]:
        rs=[np.array(fr[0][c][1])]
        for f in fr[1:]:
            a=np.array(f[c][1]); op=[a,np.array([a[0]+180,180-a[1],a[2]+180])]; op=[o+360*np.round((rs[-1]-o)/360) for o in op]; rs.append(min(op,key=lambda o:abs(o-rs[-1]).sum()))     # ângulos contínuos, sem salto de 360
        ps=[np.array(f[c][0],float) for f in fr]; e={}
        if max(abs(r-rs[0]).max() for r in rs)>1e-6: e['rotacao']=[r4(r) for r in rs]
        if max(abs(q-ps[0]).max() for q in ps)>1e-6: e['pivo']=[r4(q) for q in ps]
        if 'rotacao' not in e and abs(rs[0]-np.array(base[c][1])).max()>1e-6: e['rotacao']=[r4(rs[0])]*len(rs)      # parada nesta animação, mas diferente do modelo
        if 'pivo' not in e and abs(ps[0]-np.array(base[c][0])).max()>1e-6: e['pivo']=[r4(ps[0])]*len(ps)
        es=[q[c] for q in esc_]
        if any(np.max(np.abs(np.array(q)-BASE_S[c]))>1e-6 for q in es): e['escala']=[r4(np.ones(3)*q) if any(np.ndim(w) for w in es) else round(float(q),4) for q in es]
        if e: pt[c]=e
    fixas={c:dict(rotacao=r4(fr[0][c][1]),pivo=r4(fr[0][c][0])) for c in fr[0]}
    return dict(ms_por_quadro=d['ms'],quadros=len(fr),repete=True,poses_principais=[dict(nome=n,quadro=q) for n,q in d['nomes']],partes=pt),fixas
def escreve(o,c,**k): open(c,'w').write(json.dumps(o,ensure_ascii=False,**k))
def alt(ps): a,b=limites(ps,0,0); return (b[1]-a[1])/16
def modelo_txt(o):    # uma parte por linha, para dar para ler
    p=o.pop('partes'); s=json.dumps(o,ensure_ascii=False,indent=1)[:-2]; return s+',\n "partes": [\n'+',\n'.join('  '+json.dumps(q,ensure_ascii=False) for q in p)+'\n ]\n}\n'
SO=[a for a in MODO if a in MODELOS]
def exporta():
    for d in('modelos','peles','animacoes','armas','icones','armadura'): os.makedirs(f'{SAI}/{d}',exist_ok=True)
    tab=[]
    for n,m in MODELOS.items():
        if SO and n not in SO: continue
        partes,pele=converte(n,m['f']); pn=m.get('pele') or ('barbaro' if n.startswith('barbaro') else n); esc=1.
        if 'blocos' in m: esc=m['blocos']/alt(m['f'][0])
        esc=m.get('esc',esc)
        o=dict(nome=m['b'],unidade='1 = 1/16 de bloco; y cresce para baixo; frente = z negativo; chão em y=24',rotacao='graus, na ordem do ModelPart (aplica x, depois y, depois z)',escala_no_jogo=round(esc,4),altura_em_blocos=round(alt(m['f'][0])*esc,2))
        if pele:
            o['tamanho_da_pele']=[pele.L,pele.A]; o['pele']={}
            for i,im in enumerate(pele.img):
                nn=pn+('_'+m['tex'][i] if 'tex' in m else ''); r,a,b=receita(im,FONTES.get(pn,[]))
                if b==0: salva_png(im,f'{SAI}/peles/{nn}.png'); arq=nn+'.png'
                else: escreve(r,f'{SAI}/peles/{nn}.receita.json',separators=(',',':')); arq=nn+'.receita.json'
                o['pele'][m['tex'][i] if 'tex' in m else 'normal']=arq; print(n,arq,'pixels nossos',a,'do Minecraft',b)
        o['partes']=partes; tx=sorted({b['textura'] for p in partes for b in p.get('caixas',[])+p.get('blocos',[]) if b['textura']!='pele'}|{p['item_do_minecraft']['textura'] for p in partes if 'item_do_minecraft' in p}); o['texturas_do_minecraft']={t:[ler_mc(t).shape[1],ler_mc(t).shape[0]] for t in tx}; o['partes']=o.pop('partes'); open(f'{SAI}/modelos/{n}.json','w').write(modelo_txt(o))
        an={}
        for a,f in m['an'].items(): an[a],_=anima(f(),m['f'][0])
        if n=='esqueleto_wither': at={c:p for c,_,p in percorre(PATQ())}; no={c:p for c,_,p in percorre(MAGO())}; an['lancando_caveira']=dict(pose_unica=True,partes={c:dict(rotacao=r4(euler(p['r']))) for c,p in at.items() if c in no and p['r']!=no[c]['r']},observacao='a caveira que sai da mão esquerda é um projétil: cabeça do Wither com 5,5 pixels, na ponta do braço (parte be, y=17)')
        if n=='ghast': an['abraco'].update(dados_abraco())
        if an: open(f'{SAI}/animacoes/{n}.json','w').write('{\n'+',\n'.join(json.dumps(k)+':'+json.dumps(v,ensure_ascii=False,separators=(',',':')) for k,v in an.items())+'\n}\n')
        tab.append((n,m['b'],len(partes),alt(m['f'][0]),esc,list(an)))
    if SO: return tab
    for n,q in ARMAS.items(): a,g=FIG[n][:2]; f=n+('_3d' if n=='martelao' else ''); salva_png(a,f'{SAI}/armas/{f}.png'); escreve(dict(textura=f+'.png',tamanho_da_textura=[len(a)]*2,origem='pixel do cabo que fica na mão; ponta para cima e para a frente',cubos='[x, y, z, grossura em x, u, v]; altura e profundidade são 1',cubos_lista=q),f'{SAI}/armas/{n}.json',separators=(',',':'))
    ic=dict(meia_lua=H.PARES['a'][0][0],martelao=T.ICONE[0],duplo=H.PARES['c'][0][0],gancho=H.PARES['c'][1][0],facao=PG.ESP['a'][0],presa=PG.ESP['b'][0],tentaculo_de_ghast=EQ.ten_final()[0],manopla_podre=EQ.ic_c2()[0],elmo_de_presas=EQ.ic_elmo('a')[0],osso_furioso=EQ.ic_colar()[0],roda_de_fogo=np.concatenate([itens27.roda(q)[0] for q in range(6)]),couro_de_strider=itens27.couro()[0],botas_de_strider=itens27.botas()[0],nucleo_de_magma=np.concatenate([itens27.nucleo(q)[0] for q in range(4)]))
    for n,a in ic.items(): salva_png(a,f'{SAI}/icones/{n}.png')
    escreve({'animation':{'frametime':2}},f'{SAI}/icones/roda_de_fogo.png.mcmeta'); escreve({'animation':{'frametime':5}},f'{SAI}/icones/nucleo_de_magma.png.mcmeta')
    # Tentáculo B: figura 3D
    a,g,_=EQ.ten_final(); c,r=6,25; q=[[round(-float(g[y,x])/2,3),y-r-.5,-(x-c+.5),round(float(g[y,x]),3),x,y] for y in range(32) for x in range(32) if a[y,x,3]>100]; salva_png(a,f'{SAI}/armas/tentaculo_de_ghast.png'); escreve(dict(textura='tentaculo_de_ghast.png',tamanho_da_textura=[32,32],origem='pixel do cabo que fica na mão; ponta para cima e para a frente',na_mao=dict(escala=.62,inclinacao_x=16),cubos='[x, y, z, grossura em x, u, v]; altura e profundidade são 1',cubos_lista=q),f'{SAI}/armas/tentaculo_de_ghast.json',separators=(',',':'))
    # Cajado C: o próprio modelo no inventário
    partes,_=converte('cajado',[[P('cajado',(0,0,0),(0,0,0),itens27.cajado3d())]]); R=EQ.giro_gui(); _,e,c=EQ.cajado_gui(32); b=np.arcsin(R[0,2]); ax=np.arctan2(-R[1,2],R[2,2]); az=np.arctan2(-R[0,1],R[0,0]); G3=rot((np.degrees(ax),0,0))@rot((0,np.degrees(b),0))@rot((0,0,np.degrees(az))); assert abs(G3-R).max()<1e-6
    tx=sorted({b_['textura'] for p in partes for b_ in p['caixas']}); open(f'{SAI}/modelos/cajado.json','w').write(modelo_txt(dict(nome='Cajado do Esqueleto Wither, opção C: o modelo 3D também é o ícone',origem='ponto da mão; y cresce para baixo',na_mao=dict(escala=1.05,inclinacao_x=28),no_inventario=dict(explicacao='valores para o display.gui do Minecraft (y para cima), com a origem do modelo no centro do bloco',rotation=r4((np.degrees(ax),-np.degrees(b),-np.degrees(az))),translation=r4((-c[0]*e,c[1]*e,0)),scale=round(float(e),4),luz='máxima, sem sombra: gui_light front'),texturas_do_minecraft={t_:[ler_mc(t_).shape[1],ler_mc(t_).shape[0]] for t_ in tx},partes=partes)))
    salva_png(bota_tex(),f'{SAI}/armadura/strider_layer_1.png')
    equipamento()
    return tab
VEST={}
def equipamento():
    A=f'{SAI}/armadura'; os.makedirs(A,exist_ok=True)
    def roda(ab): q=EQ.roda_costas(ab); q['f'][0].update(figura='roda_de_fogo',c=[]); return [q]
    a,g,l=itens27.roda(0); salva_png(np.concatenate([itens27.roda(q)[0] for q in range(6)]),f'{SAI}/armas/roda_de_fogo.png'); escreve({'animation':{'frametime':2}},f'{SAI}/armas/roda_de_fogo.png.mcmeta')
    escreve(dict(textura='roda_de_fogo.png',tamanho_da_textura=[32,192],origem='centro da roda; o eixo do giro é o x da figura',observacao='32x32 por quadro, 6 quadros; os cubos usam o primeiro. Para girar suave, girar a peça e deixar o desenho parado',brilham=[i for i,(y,x) in enumerate((y,x) for y in range(32) for x in range(32) if a[y,x,3]>100) if l[y,x]],brilham_explicacao='posição, na lista, dos cubos com luz máxima',cubos='[x, y, z, grossura em x, u, v]; altura e profundidade são 1',cubos_lista=[[round(-float(g[y,x])/2,3),y-16.,-(x-16+.5),round(float(g[y,x]),3),x,y] for y in range(32) for x in range(32) if a[y,x,3]>100]),f'{SAI}/armas/roda_de_fogo.json',separators=(',',':'))
    L=dict(manopla_podre=('Manopla Podre, opção C (braçadeira)','braço direito',EQ.man_c()),colar_osso_furioso=('Osso Furioso, colar','corpo',[EQ.colar()]),nucleo_de_magma=('Núcleo de Magma, cinto','corpo',[EQ.cinto()]),elmo_de_presas=('Elmo de Presas, opção A','cabeça',EQ.elmo_a()),roda_fechada=('Roda de Fogo fechada','corpo',roda(False)),roda_aberta=('Roda de Fogo aberta (girando; não corta o braço na corrida)','corpo',roda(True)),botas_3d=('Botas de Strider','pernas',[P('perna_direita',(-1.9,12,0),(0,0,0),EQ.botas3(-1)),P('perna_esquerda',(1.9,12,0),(0,0,0),EQ.botas3(1))]))
    for n,(t_,onde,ps) in L.items():
        partes,pele=converte(n,[ps]); o=dict(nome=t_,preso_a=onde,origem={'cabeça':'pivô da cabeça do jogador (pescoço)','corpo':'pivô do corpo do jogador','pernas':'pivô do corpo; cada parte já está no pivô da sua perna'}.get(onde,'pivô do braço direito do jogador; no braço esquerdo, espelhar o x'))
        if pele:
            assert receita(pele.img[0],[])[2]==0; salva_png(pele.img[0],f'{A}/{n}.png'); o.update(tamanho_da_pele=[pele.L,pele.A],pele=n+'.png')
        open(f'{A}/{n}.json','w').write(modelo_txt(dict(o,partes=partes))); VEST[n]=(onde,ps)
    salva_png(EQ.elmo_tex('a'),f'{A}/hoglin_layer_1.png')
def bota_tex():
    a=np.zeros((32,64,4)); g=np.random.default_rng(8); V_=['#1f9a8c','#13706c','#23a596']; R_=['#a13d3d','#bd5148','#8f3437']; C_=['#5a5458','#403b40','#4c464a']; F_=['#ffd76a','#f58a1f','#c9480d','#f58a1f']
    for x in range(16):
        for y,p in((26,V_),(27,R_),(28,R_),(29,C_),(30,C_),(31,F_)): a[y,x]=cor(p[g.integers(0,len(p))])
        if x%3==1: a[27,x]=cor(V_[1])                       # pontas do musgo escorrendo
        if x%4==2: a[28,x]=cor('#f3e6d6')                   # os pelos claros
    for y in range(16,20):
        for x in range(8,12): a[y,x]=cor(F_[g.integers(0,4)])      # sola
    return a
# ================================================================ leitor: refaz o bicho só com o que está em pronto/ e os arquivos do Minecraft do jogador
def ler_mc(c):
    k='assets/'+c.replace(':','/',1); return np.array(Image.open(io.BytesIO(_z2.read(k))).convert('RGBA')).astype(float)
from base27 import _z as _z2
_ch={}
def tex(c):
    if c not in _ch:
        if c.startswith('minecraft:'): _ch[c]=ler_mc(c)
        elif c.endswith('.png'): _ch[c]=np.array(Image.open(f'{SAI}/{c}').convert('RGBA')).astype(float)
        else:
            r=json.load(open(f'{SAI}/{c}')); F=[ler_mc(f) for f in r['fontes']]; pal=[np.zeros(4)]
            for q in r['cores'][1:]: pal.append(cor(q) if isinstance(q,str) else np.append(F[q[0]][q[2],q[1],:3]*(q[3] if len(q)>3 else 1),255))
            _ch[c]=np.array(pal)[np.array(r['pixels'])]
    return _ch[c]
def le(n,var=None,anim=None,quadro=0,pasta='modelos'):
    o=json.load(open(f'{SAI}/{pasta}/{n}.json')); an=json.load(open(f'{SAI}/animacoes/{n}.json'))[anim]['partes'] if anim else {}; P_={}; raiz=[]
    pele=(tex('peles/'+o['pele'][var or next(iter(o['pele']))]) if pasta=='modelos' else tex(pasta+'/'+o['pele'])) if 'pele' in o else None
    for q in o['partes']:
        c=[]; a=an.get(q['nome'],{}); rt=a['rotacao'] if 'rotacao' in a else q['rotacao']; pv=a['pivo'] if 'pivo' in a else q['pivo']
        if 'rotacao' in a: rt=rt[quadro] if isinstance(rt[0],list) else rt
        if 'pivo' in a: pv=pv[quadro]
        for b in q.get('caixas',[]):
            t=pele if b['textura']=='pele' else tex(b['textura']); w,h,d=b['tamanho']; g=b['crescer']; fs={}
            for f in FC:
                u,v,W_,H_=ret({'dir':'esq','esq':'dir'}.get(f,f) if b.get('espelhada') else f,*b['uv'],w,h,d)
                if W_ and H_: x=t[v:v+H_,u:u+W_]; fs[f]=x[:,::-1] if b.get('espelhada') else x
            c.append(dict(p=tuple(np.array(b['canto'])-g),t=tuple(np.array(b['tamanho'])+2*np.array(g)),fs=fs,luz=b.get('brilha',False)))
        for b in q.get('blocos',[]): t=tex(b['textura']); c.append(dict(p=tuple(b['canto']),t=tuple(b['tamanho']),fs={f:t[v:v+H_,u:u+W_] for f,(u,v,W_,H_) in b['uv_por_face'].items()},luz=b.get('brilha',False)))
        if 'arma' in q:
            A=json.load(open(f"{SAI}/armas/{q['arma']}.json")); t=tex('armas/'+A['textura']); c+=[dict(p=(x,y,z),t=(e,1,1),fs={f:t[v:v+1,u:u+1] for f in FC},luz=i in A.get('brilham',())) for i,(x,y,z,e,u,v) in enumerate(A['cubos_lista'])]
        if 'item_do_minecraft' in q:
            I=q['item_do_minecraft']; t=tex(I['textura']); e=I['tamanho_do_pixel']; cx,cy=I['pixel_do_cabo']; c+=[dict(p=(-e/2,(y-cy)*e,-(x-cx+1)*e),t=(e,e,e),fs={f:t[y:y+1,x:x+1] for f in FC},luz=False) for y in range(16) for x in range(16) if t[y,x,3]>=100]
        p=P(q['nome'].split('/')[-1],tuple(pv),tuple(rt),c,[]); p['s']=(np.array(a['escala'][quadro]) if isinstance(a['escala'][quadro],list) else a['escala'][quadro]) if 'escala' in a else q.get('escala',1); P_[q['nome']]=p; (P_[q['pai']]['f'] if q['pai'] else raiz).append(p)
    return raiz
def difere(a,b): d=abs(np.array(a).astype(int)-np.array(b)).max(2); return 100*(d>10).mean()/max(((abs(np.array(a).astype(int)-FUNDO).sum(2)>20).mean()),1e-9)
def prova():
    L=(300,300); m=12; ns=SO or list(MODELOS); H_=L[1]+34; W=2*(4*(L[0]+m)+30)+m; im=Image.new('RGB',(W,64+((len(ns)+1)//2)*H_),G.ESC); d=ImageDraw.Draw(im); G.texto(d,(m,8),'Prova da exportação: cada bicho redesenhado a partir do JSON',26); G.texto(d,(m,40),'recorte da prancha aprovada  |  desenho original  |  a partir do JSON  |  JSON, costas',15,(200,200,200),False)
    for i,n in enumerate(ns):
        M_=MODELOS[n]; arq,cx,yw=M_['crop']; X_=m+(i%2)*(4*(L[0]+m)+30); Y=64+(i//2)*H_; q=Image.open(f'{AQUI}/{arq}').convert('RGB').crop(cx); q.thumbnail(L); im.paste(q,(X_,Y+28)); a=M_['f'][0]; b=le(n); pior=0; tot=[]
        for v,y in enumerate((yw,205,-40)):
            e=cabe(a,L,(y,)); mn,mx=limites(a,y); c=((mn[0]+mx[0])/2,(mn[1]+mx[1])/2); fa,fb=foto(a,y,e,L,centro=c),foto(b,y,e,L,centro=c); tot.append(difere(fa,fb))
            if v==0: im.paste(fa,(X_+L[0]+m,Y+28)); im.paste(fb,(X_+2*(L[0]+m),Y+28))
            if v==1: im.paste(fb,(X_+3*(L[0]+m),Y+28))
        an=[]
        for k,f in M_['an'].items():
            ps=f()['poses']; var='atacando' if 'atacando' in k else None
            for z in(len(ps)//4,len(ps)//2,len(ps)*3//4):
                if k=='abraco': var='atacando' if dados_abraco()['momentos']['aviso'][0]<=z<dados_abraco()['momentos']['de_volta_ao_repouso'] else 'calmo'
                e=cabe(ps[z],L,(35,)); mn,mx=limites(ps[z],35); c=((mn[0]+mx[0])/2,(mn[1]+mx[1])/2); an.append(difere(foto(ps[z],35,e,L,centro=c,ss=1),foto(le(n,var,k,z),35,e,L,centro=c,ss=1)))
        s='%s: diferença %.2f%%'%(M_['b'],max(tot))+(', animação %.2f%%'%max(an) if an else ''); print(s); G.texto(ImageDraw.Draw(im),(X_,Y+4),s,15,(120,230,140))
    im.save(f'{AQUI}/prova-exportacao{"-parte" if SO else ""}.png')
if __name__=='__main__':
    if 'exporta' in MODO:
        for t in exporta(): print(t[0],'partes',t[2],'altura natural %.2f'%t[3],'escala %.3f'%t[4],t[5])
    if 'equipamento' in MODO or 'exporta' in MODO:
        equipamento()
        for n,(onde,ps) in VEST.items():
            b=le(n,pasta='armadura'); d_=[]
            for y in(30,205): e=cabe(ps,(300,300),(y,)); mn,mx=limites(ps,y); c=((mn[0]+mx[0])/2,(mn[1]+mx[1])/2); d_.append(difere(foto(ps if n[:5]!='roda_' else [EQ.roda_costas(n=='roda_aberta')],y,e,(300,300),centro=c),foto(b,y,e,(300,300),centro=c)))
            print('peça',n,'diferença %.2f%%'%max(d_))
    if 'exporta' in MODO: import subprocess; subprocess.run([sys.executable,'-B',f'{AQUI}/animacoes27.py','exporta'],check=True)      # as animações de animacoes27.py entram por cima
    if 'prova' in MODO: prova()
