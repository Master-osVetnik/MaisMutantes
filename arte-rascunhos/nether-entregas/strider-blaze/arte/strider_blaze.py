#!/usr/bin/env python3
"""NETHER strider, NETHER blaze: leva a arte aprovada, sem mudar nada, e gera textos, receita e saques. Rodar DEPOIS de dados.py, que refaz os textos do zero.
Uso: strider_blaze.py [pasta arte-nether/pronto]"""
import json,os,shutil,sys
A=os.path.dirname(os.path.abspath(__file__)); P=sys.argv[1] if len(sys.argv)>1 else os.path.join(A,'../arte-nether/pronto'); R=os.path.join(A,'../src/main/resources'); M='assets/maismutantes/'
def abre(c): return json.load(open(c,encoding='utf-8'))
def grava(c,o): c=os.path.join(R,c); os.makedirs(os.path.dirname(c),exist_ok=True); json.dump(o,open(c,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
def copia(de,para): para=os.path.join(R,M,para); os.makedirs(os.path.dirname(para),exist_ok=True); shutil.copyfile(os.path.join(P,de),para)
for b in('strider','blaze'): copia(f'modelos/{b}.json',f'nether/modelos/{b}.json'); copia(f'animacoes/{b}.json',f'nether/animacoes/{b}.json')
# Itens
for i in('couro_de_strider','botas_de_strider','roda_de_fogo'):
    copia(f'icones/{i}.png',f'textures/item/{i}.png'); grava(f'{M}models/item/{i}.json',{'parent':'minecraft:item/generated','textures':{'layer0':f'maismutantes:item/{i}'}})
copia('icones/roda_de_fogo.png.mcmeta','textures/item/roda_de_fogo.png.mcmeta')
# Botas e roda no corpo do jogador. A roda vira duas figuras no mesmo lugar: a que brilha e a que não brilha
copia('armadura/botas_3d.json','nether/armadura/botas_3d.json'); copia('armadura/botas_3d.png','textures/entity/nether/botas_3d.png')
roda=abre(f'{P}/armas/roda_de_fogo.json'); brilham=set(roda['brilham'])
for nome,quais in(('roda_de_fogo',lambda k:k not in brilham),('roda_de_fogo_brilho',lambda k:k in brilham)):
    copia('armas/roda_de_fogo.png',f'textures/entity/nether/{nome}.png')
    grava(f'{M}nether/armas/{nome}.json',{'textura':f'{nome}.png','tamanho_da_textura':roda['tamanho_da_textura'],'cubos_lista':[c for k,c in enumerate(roda['cubos_lista']) if quais(k)]})
for m in('roda_aberta','roda_fechada'):
    o=abre(f'{P}/armadura/{m}.json'); copia(f'armadura/{m}.png',f'textures/entity/nether/{m}.png'); o['pele']={'normal':o['pele']}
    o['partes'].append({'nome':'costas/roda/brilho','pai':'costas/roda','pivo':[0,0,0],'rotacao':[0,0,0],'arma':'roda_de_fogo_brilho'})
    grava(f'{M}nether/modelos/{m}.json',o); grava(f'{M}nether/animacoes/{m}.json',{})
# Receita e saques
grava('data/maismutantes/recipes/botas_de_strider.json',{'type':'minecraft:crafting_shaped','category':'equipment','pattern':['C C','C C'],'key':{'C':{'item':'maismutantes:couro_de_strider'}},'result':{'item':'maismutantes:botas_de_strider'}})
def saque(n,a,b,saquear=2): return {'rolls':1,'entries':[{'type':'minecraft:item','name':n,'functions':[{'function':'minecraft:set_count','count':{'type':'minecraft:uniform','min':a,'max':b}},{'function':'minecraft:looting_enchant','count':{'type':'minecraft:uniform','min':0,'max':saquear}}]}]}
grava('data/maismutantes/loot_tables/entities/strider_mutante.json',{'type':'minecraft:entity','pools':[saque('maismutantes:couro_de_strider',4,5,1),saque('minecraft:string',3,8)]})
grava('data/maismutantes/loot_tables/entities/blaze_mutante.json',{'type':'minecraft:entity','pools':[{'rolls':1,'entries':[{'type':'minecraft:item','name':'maismutantes:roda_de_fogo'}],'conditions':[{'condition':'minecraft:killed_by_player'}]},saque('minecraft:blaze_rod',4,8),saque('minecraft:magma_cream',1,3)]})
for b in('strider','blaze'): grava(f'{M}models/item/{b}_mutante_spawn_egg.json',{'parent':'minecraft:item/template_spawn_egg'})
# Textos: chave: (pt, en)
T={
'entity.maismutantes.strider_mutante':('Strider Mutante','Mutant Strider'),
'entity.maismutantes.blaze_mutante':('Blaze Mutante','Mutant Blaze'),
'item.maismutantes.strider_mutante_spawn_egg':('Ovo Gerador de Strider Mutante','Mutant Strider Spawn Egg'),
'item.maismutantes.blaze_mutante_spawn_egg':('Ovo Gerador de Blaze Mutante','Mutant Blaze Spawn Egg'),
'entity.maismutantes.anel_de_fogo':('Anel de Fogo','Ring of Fire'),
'entity.maismutantes.strider_mutante.sem_couro':('O couro ainda não cresceu de novo','The leather has not grown back yet'),
'entity.maismutantes.strider_mutante.sem_chao':('Só há lava por perto: chegue mais perto da margem para descer','Only lava nearby: get closer to the shore to dismount'),
'item.maismutantes.couro_de_strider':('Couro de Strider','Strider Leather'),
'item.maismutantes.couro_de_strider.dica':('Serve para fazer as Botas de Strider','Used to make Strider Boots'),
'item.maismutantes.botas_de_strider':('Botas de Strider','Strider Boots'),
'item.maismutantes.botas_de_strider.dica':('Você anda sobre a lava, mesmo agachado','Walk on lava, even while sneaking'),
'item.maismutantes.botas_de_strider.dica2':('Não protegem do fogo nem das cachoeiras de lava','They do not protect from fire or lava falls'),
'item.maismutantes.roda_de_fogo':('Roda de Fogo','Wheel of Fire'),
'item.maismutantes.roda_de_fogo.dica':('Abre por 5 segundos: queima quem chega perto e desvia flechas','Opens for 5 seconds: burns whoever comes near and deflects arrows'),
'item.maismutantes.roda_de_fogo.dica2':('Tecla: %s. Depois, espera de 20 segundos','Key: %s. Then a 20 second wait'),
'item.maismutantes.roda_de_fogo.espera':('A roda ainda está quente: %s s','The wheel is still hot: %s s'),
'key.categories.maismutantes':('Mais Mutantes','More Mutants'),
'key.maismutantes.roda_de_fogo':('Abrir a Roda de Fogo','Open the Wheel of Fire'),
'jei.maismutantes.couro_de_strider':('O Strider Mutante é amigo: com a tesoura, ele dá um couro por dia do jogo. Também solta alguns ao morrer.','The Mutant Strider is friendly: shears give one leather per game day. It also drops some when killed.'),
'jei.maismutantes.botas_de_strider':('A lava parada e a corrente viram chão. Agachar não afunda: para mergulhar, tire as botas.','Still and flowing lava become solid ground. Sneaking does not sink you: take the boots off to dive.'),
'jei.maismutantes.roda_de_fogo':('Solta pelo Blaze Mutante, morto por um jogador. Bolas de neve apagam as chamas dele; sem nenhuma, ele cai e fica fraco. Escolha a tecla da roda nas opções de controles.','Dropped by the Mutant Blaze when killed by a player. Snowballs put out its flames; with none left it falls and is weak. Choose the wheel key in the controls options.')}
for lingua,k in(('pt_br',0),('en_us',1)):
    c=f'{M}lang/{lingua}.json'; o=abre(os.path.join(R,c)); o.update({q:v[k] for q,v in T.items()}); grava(c,o)
