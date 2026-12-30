#!/usr/bin/env python3
"""Zumbi, Afogado e Múmia (V3): copia os desenhos aprovados e escreve textos, modelos de item e saques. Roda depois de v3.py."""
import json,os,shutil
A=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(A,'..','src/main/resources'); P=os.path.join(A,'..','arte-futuro/v3-zumbi/pronto')
def grava(c,o): c=os.path.join(R,c); os.makedirs(os.path.dirname(c),exist_ok=True); json.dump(o,open(c,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
def copia(de,para): para=os.path.join(R,para); os.makedirs(os.path.dirname(para),exist_ok=True); shutil.copyfile(os.path.join(P,de),para)
ITENS=('gosma_de_zumbi','bucho_de_afogado','faixa_da_mumia')
for n in sorted(os.listdir(P)):
    if n.endswith('.json'): copia(n,f'assets/maismutantes/modelos/{n}')
    elif not n.startswith('icone_'): copia(n,f'assets/maismutantes/textures/entity/{n}')
for n in ITENS:
    copia(f'icone_{n}.png',f'assets/maismutantes/textures/item/{n}.png')
    grava(f'assets/maismutantes/models/item/{n}.json',{'parent':'minecraft:item/generated','textures':{'layer0':f'maismutantes:item/{n}'}})
pt,en={},{}
for e,(p,i,item,sq) in {'zumbi':('Zumbi Mutante','Mutant Zombie',ITENS[0],[('rotten_flesh',6,12)]),'afogado':('Afogado Mutante','Mutant Drowned',ITENS[1],[('rotten_flesh',4,8),('copper_ingot',2,5)]),'mumia':('Múmia Mutante','Mutant Mummy',ITENS[2],[('rotten_flesh',4,8),('string',4,8)])}.items():
    k=f'{e}_mutante'
    pt.update({f'entity.maismutantes.{k}':p,f'item.maismutantes.{k}_spawn_egg':f'Ovo Gerador de {p}'}); en.update({f'entity.maismutantes.{k}':i,f'item.maismutantes.{k}_spawn_egg':f'{i} Spawn Egg'})
    grava(f'assets/maismutantes/models/item/{k}_spawn_egg.json',{'parent':'minecraft:item/template_spawn_egg'})
    grava(f'data/maismutantes/loot_tables/entities/{k}.json',{'type':'minecraft:entity','pools':[{'rolls':1,'entries':[{'type':'minecraft:item','name':f'maismutantes:{item}'}],'conditions':[{'condition':'minecraft:killed_by_player'}]}]+
      [{'rolls':1,'entries':[{'type':'minecraft:item','name':f'minecraft:{n}','functions':[{'function':'minecraft:set_count','count':{'type':'minecraft:uniform','min':a,'max':b}},{'function':'minecraft:looting_enchant','count':{'type':'minecraft:uniform','min':0,'max':2}}]}]} for n,a,b in sq]})
pt.update({
'entity.maismutantes.naco_de_zumbi':'Naco de Zumbi','entity.maismutantes.vomito':'Vômito','entity.maismutantes.poca_de_vomito':'Poça de Vômito','entity.maismutantes.faixa_voando':'Faixa da Múmia',
'item.maismutantes.gosma_de_zumbi':'Gosma de Zumbi','item.maismutantes.gosma_de_zumbi.dica':'Botão direito: você vira uma poça por %s segundos','item.maismutantes.gosma_de_zumbi.dica2':'Nada acerta a poça, mas ela não ataca nem usa itens',
'item.maismutantes.bucho_de_afogado':'Bucho de Afogado','item.maismutantes.bucho_de_afogado.dica':'Botão direito: jato que machuca e atrasa','item.maismutantes.bucho_de_afogado.dica2':'Não acerta jogadores, bichos com dono nem aldeões',
'item.maismutantes.faixa_da_mumia':'Faixa da Múmia','item.maismutantes.faixa_da_mumia.dica':'Botão direito: enrola um bicho por %s segundos','item.maismutantes.faixa_da_mumia.dica2':'Não prende chefes nem mutantes',
'maismutantes.enrolado':'Enrolado! Pule várias vezes para se soltar',
'jei.maismutantes.item.gosma_de_zumbi':'Solta pelo Zumbi Mutante, morto por um jogador. A poça desliza depressa e passa por vãos de um bloco de altura. Só o vazio e o /kill a acertam. Conserta-se com bola de slime.',
'jei.maismutantes.item.bucho_de_afogado':'Solto pelo Afogado Mutante, morto por um jogador. Conserta-se com alga.',
'jei.maismutantes.item.faixa_da_mumia':'Solta pela Múmia Mutante, morta por um jogador. O bicho enrolado não anda nem bate. Depois de solto, há um intervalo até poder ser preso de novo. Conserta-se com linha.'})
en.update({
'entity.maismutantes.naco_de_zumbi':'Zombie Chunk','entity.maismutantes.vomito':'Vomit','entity.maismutantes.poca_de_vomito':'Vomit Puddle','entity.maismutantes.faixa_voando':'Mummy Wrap',
'item.maismutantes.gosma_de_zumbi':'Zombie Goo','item.maismutantes.gosma_de_zumbi.dica':'Right-click: turn into a puddle for %s seconds','item.maismutantes.gosma_de_zumbi.dica2':'Nothing can hit the puddle, but it cannot attack or use items',
'item.maismutantes.bucho_de_afogado':'Drowned Gut','item.maismutantes.bucho_de_afogado.dica':'Right-click: a jet that hurts and slows','item.maismutantes.bucho_de_afogado.dica2':'Does not hit players, owned pets or villagers',
'item.maismutantes.faixa_da_mumia':'Mummy Wrap','item.maismutantes.faixa_da_mumia.dica':'Right-click: wrap a creature for %s seconds','item.maismutantes.faixa_da_mumia.dica2':'Does not hold bosses or mutants',
'maismutantes.enrolado':'Wrapped! Jump repeatedly to break free',
'jei.maismutantes.item.gosma_de_zumbi':'Dropped by the Mutant Zombie when killed by a player. The puddle slides fast and fits through one-block-high gaps. Only the void and /kill can hit it. Repaired with slimeballs.',
'jei.maismutantes.item.bucho_de_afogado':'Dropped by the Mutant Drowned when killed by a player. Repaired with kelp.',
'jei.maismutantes.item.faixa_da_mumia':'Dropped by the Mutant Mummy when killed by a player. A wrapped creature cannot walk or strike. Once free, it cannot be wrapped again for a while. Repaired with string.'})
for l,novo in(('pt_br',pt),('en_us',en)):
    c=f'assets/maismutantes/lang/{l}.json'; o=json.load(open(os.path.join(R,c),encoding='utf-8')); o.update(novo); grava(c,o)
# quem as faixas não prendem, além dos nossos mutantes. Os de outros mods só contam se o mod existir
grava('data/maismutantes/tags/entity_types/nao_enrola.json',{'replace':False,'values':['minecraft:ender_dragon','minecraft:wither','minecraft:warden','minecraft:elder_guardian',{'id':'#forge:bosses','required':False}]+[{'id':f'mutantmonsters:mutant_{n}','required':False} for n in('zombie','creeper','skeleton','enderman','snow_golem')]})
