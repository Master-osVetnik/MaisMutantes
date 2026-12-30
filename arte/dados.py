#!/usr/bin/env python3
"""Textos, modelos de item e saques."""
import json,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src/main/resources')
def grava(c,o): c=os.path.join(R,c); os.makedirs(os.path.dirname(c),exist_ok=True); json.dump(o,open(c,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
# espécie: (pt, en, item, nome pt, nome en, dica pt, dica en, saques comuns (item, mín, máx))
F={
'vaca':('Vaca Mutante','Mutant Cow','chifre_touro','Chifre do Touro','Bull Horn','Botão direito: investida que derruba quem estiver na frente','Right-click: charge and knock down whatever is ahead',[('beef',6,12),('leather',5,10)]),
'galinha':('Galinha Mutante','Mutant Chicken','ovo_explosivo','Ovo Explosivo','Explosive Egg','Botão direito: atira. Explode sem quebrar blocos','Right-click: throw. Explodes without breaking blocks',[('chicken',5,9),('feather',8,16)]),
'porco':('Porco Mutante','Mutant Pig','pernil_mutante','Pernil Mutante','Mutant Ham','Comida que não acaba na primeira mordida: rende 24','Food that lasts 24 meals',[('porkchop',8,14)]),
'ovelha':('Ovelha Mutante','Mutant Sheep','la_estatica','Lã Estática','Static Wool','Botão direito: descarga elétrica nos bichos em volta','Right-click: shock nearby creatures',[('white_wool',10,20),('mutton',5,9)]),
'allay':('Allay Mutante','Mutant Allay','sino_allay','Sino do Allay','Allay Bell','Botão direito: regeneração para você, jogadores e bichos domados por perto','Right-click: regeneration for you, nearby players and tamed pets',[('amethyst_shard',6,12)]),
'coelho':('Coelho Mutante','Mutant Rabbit','pe_coelho','Pé de Coelho Mutante','Mutant Rabbit Foot','Botão direito: salto enorme. No inventário, cair não machuca','Right-click: huge leap. While carried, no fall damage',[('rabbit',4,8),('rabbit_hide',4,8),('rabbit_foot',1,2)]),
'abelha':('Abelha Mutante','Mutant Bee','ferrao_mutante','Ferrão Mutante','Mutant Stinger','Espada que envenena','A poisonous sword',[('honeycomb',6,12),('honey_bottle',2,4)]),
'cabra':('Cabra Mutante','Mutant Goat','trombeta_cabra','Trombeta da Cabra','Goat Trumpet','Botão direito: grito que arremessa quem está na frente e dá força','Right-click: a blast that launches creatures and gives strength',[('leather',4,8),('mutton',4,8)]),
'lula':('Lula Mutante','Mutant Squid','tentaculo_mutante','Tentáculo Mutante','Mutant Tentacle','Botão direito: puxa a criatura que você está olhando','Right-click: pull the creature you are looking at',[('ink_sac',8,16),('glow_ink_sac',2,5)]),
'tartaruga':('Tartaruga Mutante','Mutant Turtle','casco_mutante','Casco Mutante','Mutant Shell','Botão direito: quase nada machuca você por 7 segundos','Right-click: resist almost all damage for 7 seconds',[('scute',4,8),('seagrass',4,8)]),
'aldeao':('Aldeão Mutante','Mutant Villager','contrato_aldeao','Contrato do Aldeão','Villager Contract','Botão direito: 10 minutos de descontos nas vilas','Right-click: 10 minutes of village discounts',[('emerald',10,20),('bread',3,6)]),
'aranha':('Aranha Mutante','Mutant Spider','glandula_teia','Glândula de Teia','Web Gland','Botão direito: prende na teia a criatura que você está olhando','Right-click: web the creature you are looking at',[('string',10,20),('spider_eye',4,8)]),
'raposa':('Raposa Mutante','Mutant Fox','cauda_espectral','Cauda Espectral','Spectral Tail','Botão direito: invisível e veloz por 12 segundos','Right-click: invisible and fast for 12 seconds',[('sweet_berries',6,12),('ender_pearl',1,3)]),
'cavalo':('Cavalo Mutante','Mutant Horse','ferradura_mutante','Ferradura Mutante','Mutant Horseshoe','Botão direito: muito veloz por 30 segundos, junto com a montaria','Right-click: very fast for 30 seconds, mount included',[('leather',6,12),('golden_apple',1,2)]),
}
QT={'galinha':8}
pt={'itemGroup.maismutantes':'Mais Mutantes','entity.maismutantes.ovo_explosivo':'Ovo Explosivo'}; en={'itemGroup.maismutantes':'More Mutants','entity.maismutantes.ovo_explosivo':'Explosive Egg'}
pt['item.maismutantes.sino_allay.dica2']='Agachado: traz até você os itens caídos'; en['item.maismutantes.sino_allay.dica2']='Sneaking: bring nearby dropped items to you'
pt['item.maismutantes.sino_allay.espera']='O sino ainda ressoa: %s s'; en['item.maismutantes.sino_allay.espera']='The bell is still ringing: %s s'
for e,(p,i,it,np_,ni,dp,di,sq) in F.items():
    k=f'{e}_mutante'
    pt.update({f'entity.maismutantes.{k}':p,f'item.maismutantes.{k}_spawn_egg':f'Ovo Gerador de {p}',f'item.maismutantes.{it}':np_,f'item.maismutantes.{it}.dica':dp})
    en.update({f'entity.maismutantes.{k}':i,f'item.maismutantes.{k}_spawn_egg':f'{i} Spawn Egg',f'item.maismutantes.{it}':ni,f'item.maismutantes.{it}.dica':di})
    grava(f'assets/maismutantes/models/item/{it}.json',{'parent':'minecraft:item/'+('handheld' if it=='ferrao_mutante' else 'generated'),'textures':{'layer0':f'maismutantes:item/{it}'}})
    grava(f'assets/maismutantes/models/item/{k}_spawn_egg.json',{'parent':'minecraft:item/template_spawn_egg'})
    ent={'type':'minecraft:item','name':f'maismutantes:{it}'}
    if QT.get(e,1)>1: ent['functions']=[{'function':'minecraft:set_count','count':QT[e]}]
    grava(f'data/maismutantes/loot_tables/entities/{k}.json',{'type':'minecraft:entity','pools':[{'rolls':1,'entries':[ent],'conditions':[{'condition':'minecraft:killed_by_player'}]}]+
      [{'rolls':1,'entries':[{'type':'minecraft:item','name':f'minecraft:{n}','functions':[{'function':'minecraft:set_count','count':{'type':'minecraft:uniform','min':a,'max':b}},{'function':'minecraft:looting_enchant','count':{'type':'minecraft:uniform','min':0,'max':2}}]}]} for n,a,b in sq]})
# Mutagênico: (pt, en, dica pt, dica en, vidro do próprio Minecraft; None = ícone simples). Texturas aprovadas em arte-futuro/pocao/aprovados/
for i,(p,e,dp,de,vidro) in {
'coracao_warden':('Coração do Warden','Warden Heart','No suporte de poções, com a Poção Estranha, faz o Mutagênico','In a brewing stand, turns Awkward Potions into Mutagen',None),
'mutagenico':('Mutagênico','Mutagen','Instável. Misture pólvora para arremessar.','Unstable. Add gunpowder to throw it.','potion'),
'mutagenico_arremessavel':('Mutagênico Arremessável','Splash Mutagen','Transforma em mutantes os bichos atingidos','Turns the creatures it hits into mutants','splash_potion'),
'mutagenico_prolongado':('Mutagênico Prolongado','Lingering Mutagen','Deixa uma nuvem que transforma bichos em mutantes','Leaves a cloud that turns creatures into mutants','lingering_potion')}.items():
    pt.update({f'item.maismutantes.{i}':p,f'item.maismutantes.{i}.dica':dp}); en.update({f'item.maismutantes.{i}':e,f'item.maismutantes.{i}.dica':de})
    t={'layer0':f'maismutantes:item/{i}'}
    if vidro: t['layer1']=f'minecraft:item/{vidro}'
    grava(f'assets/maismutantes/models/item/{i}.json',{'parent':'minecraft:item/generated','textures':t})
pt.update({'entity.maismutantes.mutagenico':'Mutagênico','entity.maismutantes.nuvem_mutagenica':'Nuvem Mutagênica','jei.maismutantes.mutacao':'Mutação',
'jei.maismutantes.coracao':'O Warden, morto por um jogador, solta o coração em %s%% das vezes. Cada baú da Cidade Antiga tem %s%% de chance de guardar um.',
'jei.maismutantes.mutagenico':'O frasco comum não faz nada: não se bebe nem se usa nos bichos. No suporte de poções, a pólvora faz o de arremessar, e o Bafo do Dragão faz deste o prolongado.',
'jei.maismutantes.regras':'Funciona sempre, sem ferir ninguém. Filhotes, jogadores e bichos sem mutante não mudam. O que o bicho carregava cai no chão.'})
en.update({'entity.maismutantes.mutagenico':'Mutagen','entity.maismutantes.nuvem_mutagenica':'Mutagen Cloud','jei.maismutantes.mutacao':'Mutation',
'jei.maismutantes.coracao':'A Warden killed by a player drops its heart %s%% of the time. Each Ancient City chest has a %s%% chance to hold one.',
'jei.maismutantes.mutagenico':'The plain bottle does nothing: it cannot be drunk or used on creatures. In a brewing stand, gunpowder makes the splash version, and dragon breath turns that into the lingering one.',
'jei.maismutantes.regras':'It always works and never hurts anyone. Babies, players and creatures without a mutant do not change. Whatever the creature carried drops to the ground.'})
# Nether. id: (pt, en, saques comuns). A arma sai pelo código, conforme a versão
for e,(p,i,sq) in {
'piglin_barbaro':('Piglin Bárbaro Mutante','Mutant Piglin Brute',[('gold_ingot',4,9),('gilded_blackstone',1,4)]),
'piglin':('Piglin Mutante','Mutant Piglin',[('gold_ingot',2,6),('gold_nugget',6,14)]),
'piglin_zumbi':('Piglin Zumbi Mutante','Mutant Zombified Piglin',[('rotten_flesh',6,12),('gold_nugget',6,14)])}.items():
    k=f'{e}_mutante'
    pt.update({f'entity.maismutantes.{k}':p,f'item.maismutantes.{k}_spawn_egg':f'Ovo Gerador de {p}'}); en.update({f'entity.maismutantes.{k}':i,f'item.maismutantes.{k}_spawn_egg':f'{i} Spawn Egg'})
    grava(f'assets/maismutantes/models/item/{k}_spawn_egg.json',{'parent':'minecraft:item/template_spawn_egg'})
    grava(f'data/maismutantes/loot_tables/entities/{k}.json',{'type':'minecraft:entity','pools':[{'rolls':1,'entries':[{'type':'minecraft:item','name':f'minecraft:{n}','functions':[{'function':'minecraft:set_count','count':{'type':'minecraft:uniform','min':a,'max':b}},{'function':'minecraft:looting_enchant','count':{'type':'minecraft:uniform','min':0,'max':2}}]}]} for n,a,b in sq]})
B='Piglin Bárbaro Mutante'; Be='Mutant Piglin Brute'
for i,(p,e,dp,de,dp2,de2,jp,je,grande) in {
'machadao_meia_lua':('Machadão Meia-lua','Half-moon Great Axe','Acerta todos à sua frente','Hits everyone in front of you','Um em cada mão: ataques mais rápidos','One in each hand: faster attacks',f'Solto pelo {B} da versão Meia-lua, morto por um jogador.',f'Dropped by the Half-moon {Be} when killed by a player.',1),
'martelao':('Martelão','Great Hammer','Lento. Empurra o alvo e quem está em volta dele','Slow. Knocks back the target and everyone around it','Usa as duas mãos: com a outra ocupada, perde metade do dano e não empurra','Two-handed: with the other hand full it deals half damage and knocks nobody back',f'Solto pelo {B} da versão Martelão, morto por um jogador.',f'Dropped by the Great Hammer {Be} when killed by a player.',1),
'machadao_duplo':('Machadão Duplo','Double Great Axe','Bate mais forte em quem está preso pelo Gancho','Hits harder on anyone caught by the Hook','Com o Gancho na outra mão, também prende, a cada 5 segundos','With the Hook in the other hand it also catches, every 5 seconds',f'O {B} da versão Duplo e Gancho solta uma das duas armas, por sorteio, quando morto por um jogador.',f'The Double and Hook {Be} drops one of its two weapons at random when killed by a player.',1),
'machadao_gancho':('Machadão de Gancho','Hook Great Axe','Prende o alvo: ele fica lento por 3 segundos','Catches the target: slowed for 3 seconds','Combina com o Machadão Duplo na mão direita','Pairs with the Double Great Axe in the main hand',f'O {B} da versão Duplo e Gancho solta uma das duas armas, por sorteio, quando morto por um jogador.',f'The Double and Hook {Be} drops one of its two weapons at random when killed by a player.',1),
'facao':('Facão','Machete','O terceiro acerto seguido bate 50% mais forte','Every third hit in a row deals 50% more',None,None,'Solto pelo Piglin Mutante da versão Facão, morto por um jogador.','Dropped by the Machete Mutant Piglin when killed by a player.',0),
'presa':('Presa','Tusk','Cada acerto seguido acelera o próximo, até 5','Each hit in a row speeds up the next, up to 5',None,None,'Solta pelo Piglin Mutante da versão Presa, morto por um jogador.','Dropped by the Tusk Mutant Piglin when killed by a player.',0)}.items():
    k=f'item.maismutantes.{i}'; pt.update({k:p,k+'.dica':dp,f'jei.maismutantes.arma.{i}':jp}); en.update({k:e,k+'.dica':de,f'jei.maismutantes.arma.{i}':je})
    if dp2: pt[k+'.dica2']=dp2; en[k+'.dica2']=de2
    m={'parent':'minecraft:item/handheld','textures':{'layer0':f'maismutantes:item/{i}'}}
    if grande: m['display']={f'{v}_{l}hand':{'rotation':[0,s*r,s*-g],'translation':t,'scale':[z]*3} for v,r,g,t,z in(('thirdperson',-90,-55,[0,6.5,1],1.35),('firstperson',-90,-25,[1.13,4.2,1.13],.9)) for l,s in(('right',1),('left',-1))}
    grava(f'assets/maismutantes/models/item/{i}.json',m)
# Acessórios. id: (espaço do Curios, pt, en, 2 linhas de dica pt, en, JEI pt, en)
ESPACO={}
for i,(onde,p,e,dp,de,dp2,de2,jp,je) in {
'manopla_podre':('hands','Manopla Podre','Rotten Gauntlet','Cada acerto recupera meio coração, com qualquer arma','Each hit heals half a heart, with any weapon','Os Piglins Zumbis por perto lutam do seu lado','Nearby Zombified Piglins fight on your side','Solta pelo Piglin Zumbi Mutante, morto por um jogador. Os Piglins Zumbis nunca atacam outro jogador por você. Se você bater em um deles, ele deixa de ajudar por um tempo.','Dropped by the Mutant Zombified Piglin when killed by a player. Zombified Piglins never attack another player for you. Hit one of them and it stops helping for a while.'),
'osso_furioso':('necklace','Osso Furioso','Furious Bone','Quanto menos vida você tem, mais forte bate','The less health you have, the harder you hit','Vale com qualquer arma, e também com arco','Works with any weapon, bows included','Solto pelo Zoglin Mutante, morto por um jogador, só na segunda e última vez que ele cai. O máximo chega com um quinto da vida.','Dropped by the Mutant Zoglin when killed by a player, only the second and last time it falls. The bonus peaks at a fifth of your health.'),
'roda_de_fogo':('back','Roda de Fogo','Wheel of Fire','Abre por 5 segundos: queima quem chega perto e desvia flechas','Opens for 5 seconds: burns whoever comes near and deflects arrows','Tecla: %s. Depois, espera de 20 segundos','Key: %s. Then a 20 second wait','Solta pelo Blaze Mutante, morto por um jogador. Bolas de neve apagam as chamas dele; sem nenhuma, ele cai e fica fraco. Escolha a tecla da roda nas opções de controles.','Dropped by the Mutant Blaze when killed by a player. Snowballs put out its flames; with none left it falls and is weak. Choose the wheel key in the controls options.'),
'nucleo_de_magma':('belt','Núcleo de Magma','Magma Core','Liga sozinho ao pegar fogo ou cair na lava: %s segundos sem se queimar','Turns on by itself when you catch fire or fall into lava: %s seconds without burning','Espera: %s segundos, contados de quando liga','Cooldown: %s seconds, counted from when it turns on','Solto pelo Cubo de Magma Mutante, morto por um jogador. Só o grande o solta; os 4 menores não soltam nada.','Dropped by the Mutant Magma Cube when killed by a player. Only the big one drops it; the 4 smaller ones drop nothing.')}.items():
    k=f'item.maismutantes.{i}'; pt.update({k:p,k+'.dica':dp,k+'.dica2':dp2,f'jei.maismutantes.acessorio.{i}':jp}); en.update({k:e,k+'.dica':de,k+'.dica2':de2,f'jei.maismutantes.acessorio.{i}':je})
    ESPACO.setdefault(onde,[]).append(f'maismutantes:{i}')
    grava(f'assets/maismutantes/models/item/{i}.json',{'parent':'minecraft:item/generated','textures':{'layer0':f'maismutantes:item/{i}'}})
for onde,l in ESPACO.items(): grava(f'data/curios/tags/items/{onde}.json',{'replace':False,'values':l})
grava('data/maismutantes/curios/entities/player.json',{'entities':['player'],'slots':sorted(ESPACO)})
pt['item.maismutantes.no_inventario']='Funciona guardado no inventário'; en['item.maismutantes.no_inventario']='Works while carried in the inventory'
# NETHER ghast: textos e saques. As figuras e o modelo 3D do Tentáculo saem de arte/ghast.py
pt.update({'entity.maismutantes.ghast_mutante':'Ghast Mutante','item.maismutantes.ghast_mutante_spawn_egg':'Ovo Gerador de Ghast Mutante','entity.maismutantes.ghast_pequeno':'Ghast Pequeno','entity.maismutantes.bola_de_ghast':'Bola de Fogo','entity.maismutantes.abraco_do_ghast':'Abraço do Ghast',
'entity.maismutantes.abraco_do_ghast.preso':'Preso! Bata no Ghast para ele soltar','item.maismutantes.tentaculo_de_ghast':'Tentáculo de Ghast','item.maismutantes.tentaculo_de_ghast.dica':'Botão direito: puxa a criatura ou os itens caídos na mira','item.maismutantes.tentaculo_de_ghast.dica2':'Agachado: joga a criatura para o alto. Funciona nas duas mãos',
'jei.maismutantes.arma.tentaculo_de_ghast':'Solto pelo Ghast Mutante, morto por um jogador.'})
en.update({'entity.maismutantes.ghast_mutante':'Mutant Ghast','item.maismutantes.ghast_mutante_spawn_egg':'Mutant Ghast Spawn Egg','entity.maismutantes.ghast_pequeno':'Small Ghast','entity.maismutantes.bola_de_ghast':'Fireball','entity.maismutantes.abraco_do_ghast':'Ghast Hug',
'entity.maismutantes.abraco_do_ghast.preso':'Caught! Hit the Ghast to break free','item.maismutantes.tentaculo_de_ghast':'Ghast Tentacle','item.maismutantes.tentaculo_de_ghast.dica':'Right-click: pull the creature or dropped items you aim at','item.maismutantes.tentaculo_de_ghast.dica2':'Sneaking: throw the creature into the air. Works in either hand',
'jei.maismutantes.arma.tentaculo_de_ghast':'Dropped by the Mutant Ghast when killed by a player.'})
grava('assets/maismutantes/models/item/ghast_mutante_spawn_egg.json',{'parent':'minecraft:item/template_spawn_egg'})
grava('data/maismutantes/loot_tables/entities/ghast_mutante.json',{'type':'minecraft:entity','pools':[{'rolls':1,'entries':[{'type':'minecraft:item','name':'maismutantes:tentaculo_de_ghast'}],'conditions':[{'condition':'minecraft:killed_by_player'}]}]+
  [{'rolls':1,'entries':[{'type':'minecraft:item','name':f'minecraft:{n}','functions':[{'function':'minecraft:set_count','count':{'type':'minecraft:uniform','min':a,'max':b}},{'function':'minecraft:looting_enchant','count':{'type':'minecraft:uniform','min':0,'max':2}}]}]} for n,a,b in [('gunpowder',6,14),('fire_charge',3,6)]]})
grava('assets/maismutantes/lang/pt_br.json',pt); grava('assets/maismutantes/lang/en_us.json',en)
