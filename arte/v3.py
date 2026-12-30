#!/usr/bin/env python3
"""Axolote e Morcego (V3): copia os desenhos aprovados e escreve textos, modelos de item, saques e o espaço do amuleto. Roda depois de dados.py."""
import json,os,shutil
A=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(A,'..','src/main/resources'); P=os.path.join(A,'..','arte-futuro/v3-axolote-morcego/pronto')
def grava(c,o): c=os.path.join(R,c); os.makedirs(os.path.dirname(c),exist_ok=True); json.dump(o,open(c,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
def copia(de,para): para=os.path.join(R,para); os.makedirs(os.path.dirname(para),exist_ok=True); shutil.copyfile(os.path.join(P,de),para)
for n in('axolote','morcego','morcego_poses'): copia(n+'.json',f'assets/maismutantes/modelos/{n}.json')
for n in('axolote_rosa','axolote_marrom','axolote_dourado','axolote_ciano','axolote_azul','morcego','morcego_brilho'): copia(n+'.png',f'assets/maismutantes/textures/entity/{n}.png')
for n in('branquia','sonar'):
    copia(f'icone_{n}.png',f'assets/maismutantes/textures/item/{n}.png')
    grava(f'assets/maismutantes/models/item/{n}.json',{'parent':'minecraft:item/generated','textures':{'layer0':f'maismutantes:item/{n}'}})
pt,en={},{}
for e,(p,i,item,sq) in {'axolote':('Axolote Mutante','Mutant Axolotl','branquia',[('tropical_fish',4,8)]),'morcego':('Morcego Mutante','Mutant Bat','sonar',[('phantom_membrane',2,4)])}.items():
    k=f'{e}_mutante'
    pt.update({f'entity.maismutantes.{k}':p,f'item.maismutantes.{k}_spawn_egg':f'Ovo Gerador de {p}'}); en.update({f'entity.maismutantes.{k}':i,f'item.maismutantes.{k}_spawn_egg':f'{i} Spawn Egg'})
    grava(f'assets/maismutantes/models/item/{k}_spawn_egg.json',{'parent':'minecraft:item/template_spawn_egg'})
    grava(f'data/maismutantes/loot_tables/entities/{k}.json',{'type':'minecraft:entity','pools':[{'rolls':1,'entries':[{'type':'minecraft:item','name':f'maismutantes:{item}'}],'conditions':[{'condition':'minecraft:killed_by_player'}]}]+
      [{'rolls':1,'entries':[{'type':'minecraft:item','name':f'minecraft:{n}','functions':[{'function':'minecraft:set_count','count':{'type':'minecraft:uniform','min':a,'max':b}},{'function':'minecraft:looting_enchant','count':{'type':'minecraft:uniform','min':0,'max':2}}]}]} for n,a,b in sq]})
pt.update({
'entity.maismutantes.axolote_mutante.sem_branquia':'A brânquia dele ainda está crescendo','entity.maismutantes.axolote_mutante.sem_fome':'Ele está bem e sem fome',
'item.maismutantes.branquia':'Brânquia','item.maismutantes.branquia.dica':'No golpe que mataria você, enche sua vida de uma vez','item.maismutantes.branquia.dica2':'Não se gasta. Depois, espera de %s minutos',
'item.maismutantes.branquia.salvou':'A Brânquia salvou você',
'jei.maismutantes.acessorio.branquia':'Presente do Axolote Mutante: com a vida cheia, dê a ele um balde de peixe tropical e uma brânquia se solta, no máximo uma a cada 3 dias. Também é solta por ele quando morto por um jogador. Age antes do Totem da Imortalidade, que não é gasto; durante a espera, o Totem funciona como sempre.',
'item.maismutantes.sonar':'Sonar','item.maismutantes.sonar.dica':'Botão direito: mostra os bichos através das paredes por %s segundos','item.maismutantes.sonar.dica2':'Vermelho: monstro. Amarelo: calmo. Só você vê',
'jei.maismutantes.item.sonar':'Solto pelo Morcego Mutante, morto por um jogador. Conserta-se com Membrana de Phantom.'})
en.update({
'entity.maismutantes.axolote_mutante.sem_branquia':'Its gill is still growing back','entity.maismutantes.axolote_mutante.sem_fome':'It is healthy and not hungry',
'item.maismutantes.branquia':'Gill','item.maismutantes.branquia.dica':'On a blow that would kill you, refills your health at once','item.maismutantes.branquia.dica2':'Never used up. Then a %s minute wait',
'item.maismutantes.branquia.salvou':'The Gill saved you',
'jei.maismutantes.acessorio.branquia':'A gift from the Mutant Axolotl: at full health, feed it a bucket of tropical fish and a gill comes loose, at most once every 3 days. It also drops one when killed by a player. It acts before the Totem of Undying, which is not used up; during the wait the Totem works as usual.',
'item.maismutantes.sonar':'Sonar','item.maismutantes.sonar.dica':'Right-click: shows creatures through walls for %s seconds','item.maismutantes.sonar.dica2':'Red: monster. Yellow: calm. Only you can see it',
'jei.maismutantes.item.sonar':'Dropped by the Mutant Bat when killed by a player. Repaired with Phantom Membrane.'})
for l,novo in(('pt_br',pt),('en_us',en)):
    c=f'assets/maismutantes/lang/{l}.json'; o=json.load(open(os.path.join(R,c),encoding='utf-8')); o.update(novo); grava(c,o)
modelo=json.load(open(os.path.join(R,'data/curios/tags/items/necklace.json'),encoding='utf-8')); modelo['values']=['maismutantes:branquia']; grava('data/curios/tags/items/charm.json',modelo)
c='data/maismutantes/curios/entities/player.json'; o=json.load(open(os.path.join(R,c),encoding='utf-8')); o['slots']=sorted(set(o['slots'])|{'charm'}); grava(c,o)
