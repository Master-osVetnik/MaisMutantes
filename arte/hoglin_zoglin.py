#!/usr/bin/env python3
"""Recursos do Hoglin, do Zoglin, do Elmo e do ícone do Osso (o resto dele está em dados.py e nether.py). Rodar depois de dados.py, que refaz os textos do zero."""
import json,os,shutil
A=os.path.dirname(os.path.abspath(__file__))
P=next(p for p in (os.path.join(A,x,'arte-nether/pronto') for x in ('..','../../../../MaisMutantes-1.20.1')) if os.path.isdir(p))
R=os.path.join(A,'../src/main/resources'); N='assets/maismutantes/'
def grava(c,o): c=os.path.join(R,c); os.makedirs(os.path.dirname(c),exist_ok=True); json.dump(o,open(c,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
def copia(de,para): para=os.path.join(R,N,para); os.makedirs(os.path.dirname(para),exist_ok=True); shutil.copyfile(os.path.join(P,de),para)
def ler(c): return json.load(open(c,encoding='utf-8'))
for m in ('hoglin','zoglin'):
    for d in ('modelos','animacoes'): copia(f'{d}/{m}.json',f'nether/{d}/{m}.json')
# Peças de vestir: mesmo desenho, com o nome da pele no formato que Forma lê
for i in ('elmo_de_presas',):
    o=ler(f'{P}/armadura/{i}.json'); o['pele']={'normal':o['pele']}
    grava(f'{N}nether/modelos/{i}.json',o); grava(f'{N}nether/animacoes/{i}.json',{}); copia(f'armadura/{i}.png',f'textures/entity/nether/{i}.png')
copia('armadura/hoglin_layer_1.png','textures/models/armor/hoglin_layer_1.png')
for i in ('elmo_de_presas','osso_furioso'):
    copia(f'icones/{i}.png',f'textures/item/{i}.png')
    if i!='osso_furioso': grava(f'{N}models/item/{i}.json',{'parent':'minecraft:item/generated','textures':{'layer0':f'maismutantes:item/{i}'}})
T={}
def bicho(e,p,i,item,saques):
    k=f'{e}_mutante'; T[f'entity.maismutantes.{k}']=(p,i); T[f'item.maismutantes.{k}_spawn_egg']=(f'Ovo Gerador de {p}',f'{i} Spawn Egg')
    grava(f'{N}models/item/{k}_spawn_egg.json',{'parent':'minecraft:item/template_spawn_egg'})
    grava(f'data/maismutantes/loot_tables/entities/{k}.json',{'type':'minecraft:entity','pools':[{'rolls':1,'entries':[{'type':'minecraft:item','name':f'maismutantes:{item}'}],'conditions':[{'condition':'minecraft:killed_by_player'}]}]+
      [{'rolls':1,'entries':[{'type':'minecraft:item','name':f'minecraft:{n}','functions':[{'function':'minecraft:set_count','count':{'type':'minecraft:uniform','min':a,'max':b}},{'function':'minecraft:looting_enchant','count':{'type':'minecraft:uniform','min':0,'max':2}}]}]} for n,a,b in saques]})
bicho('hoglin','Hoglin Mutante','Mutant Hoglin','elmo_de_presas',[('porkchop',6,12),('leather',4,8)])
bicho('zoglin','Zoglin Mutante','Mutant Zoglin','osso_furioso',[('rotten_flesh',8,14),('bone',4,8)])
T.update({
'item.maismutantes.elmo_de_presas':('Elmo de Presas','Tusk Helm'),
'item.maismutantes.elmo_de_presas.dica':('Correndo: joga para o alto quem estiver no caminho','While sprinting: tosses whoever is in the way'),
'jei.maismutantes.item.elmo_de_presas':('Solto pelo Hoglin Mutante, morto por um jogador. Os monstros jogados para o alto se ferem; os bichos mansos, não. Conserta-se com couro.','Dropped by the Mutant Hoglin when killed by a player. Tossed monsters are hurt; peaceful creatures are not. Repaired with leather.')})
for l,q in (('pt_br',0),('en_us',1)):
    c=f'{N}lang/{l}.json'; o=ler(os.path.join(R,c)); o.update({k:v[q] for k,v in T.items()}); grava(c,o)
