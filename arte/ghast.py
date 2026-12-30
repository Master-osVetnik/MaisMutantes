#!/usr/bin/env python3
"""Leva ao mod o que é do Ghast em arte-nether/pronto/ (modelo, animações, receitas das peles, ícone) e monta o modelo 3D do Tentáculo na mão. Uso: ghast.py [pasta pronto]"""
import json,os,shutil,sys
A=os.path.dirname(os.path.abspath(__file__)); P=sys.argv[1] if len(sys.argv)>1 else os.path.join(A,'../arte-nether/pronto'); R=os.path.join(A,'../src/main/resources/assets/maismutantes')
def copia(de,para): para=os.path.join(R,para); os.makedirs(os.path.dirname(para),exist_ok=True); shutil.copyfile(os.path.join(P,de),para)
def grava(c,o): json.dump(o,open(os.path.join(R,c),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
for d in ('modelos','animacoes'): copia(f'{d}/ghast.json',f'nether/{d}/ghast.json')
for q in ('calmo','atacando'): copia(f'peles/ghast_{q}.receita.json',f'nether/peles/ghast_{q}.receita.json')
copia('icones/tentaculo_de_ghast.png','textures/item/tentaculo_de_ghast.png')
# Na mão: um cubo por pixel com a grossura do desenho aprovado, deitado no plano do ícone (como as outras armas); no inventário, o ícone.
g={(c[4],c[5]):c[3] for c in json.load(open(f'{P}/armas/tentaculo_de_ghast.json'))['cubos_lista']}; el=[]
for (x,y),e in sorted(g.items()):
    v=lambda a,b: g.get((x+a,y+b),0)<e-.001; uv=[(x+.1)/2,(y+.1)/2,(x+.9)/2,(y+.9)/2]; f=['north','south']+[n for n,a,b in (('up',0,-1),('down',0,1),('west',-1,0),('east',1,0)) if v(a,b)]
    el.append({'from':[x/2,16-(y+1)/2,round(8-e/4,3)],'to':[(x+1)/2,16-y/2,round(8+e/4,3)],'faces':{n:{'uv':uv,'texture':'#0'} for n in f}})
t='maismutantes:item/tentaculo_de_ghast'
mao={f'{v}_{l}hand':{'rotation':[0,s*r,s*-w],'translation':q,'scale':[z]*3} for v,r,w,q,z in (('thirdperson',-90,-55,[0,6.5,1],1.35),('firstperson',-90,-25,[1.13,4.2,1.13],.9)) for l,s in (('right',1),('left',-1))}
grava('models/item/tentaculo_de_ghast_3d.json',{'gui_light':'front','textures':{'0':t,'particle':t},'elements':el,'display':mao})
grava('models/item/tentaculo_de_ghast_icone.json',{'parent':'minecraft:item/generated','textures':{'layer0':t}})
i={'parent':t+'_icone'}
grava('models/item/tentaculo_de_ghast.json',{'parent':'minecraft:item/generated','textures':{'layer0':t},'loader':'forge:separate_transforms','base':{'parent':t+'_3d'},'perspectives':{'gui':i,'ground':i,'fixed':i}})
print(len(el),'cubos no tentáculo')
