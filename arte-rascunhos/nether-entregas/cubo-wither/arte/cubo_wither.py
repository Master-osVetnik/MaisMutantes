#!/usr/bin/env python3
"""Cubo de Magma, Esqueleto Wither, Núcleo de Magma e Cajado: leva a arte aprovada e gera textos, saques e modelos. Rodar depois de dados.py e nether.py."""
import json,os,shutil
A=os.path.dirname(os.path.abspath(__file__)); S=os.path.join(A,'../src/main/resources'); R=S+'/assets/maismutantes'
P=next(p for p in (A+'/../arte-nether/pronto',A+'/../../../../MaisMutantes-1.20.1/arte-nether/pronto') if os.path.isdir(p))
def grava(c,o):
    c=os.path.join(S,c); os.makedirs(os.path.dirname(c),exist_ok=True)
    with open(c,'w',encoding='utf8') as f: json.dump(o,f,ensure_ascii=False,indent=1)
def copia(de,para): para=os.path.join(R,para); os.makedirs(os.path.dirname(para),exist_ok=True); shutil.copyfile(os.path.join(P,de),para)
for m in ('cubo_de_magma','esqueleto_wither'):
    for d in ('modelos','animacoes'): copia(f'{d}/{m}.json',f'nether/{d}/{m}.json')
copia('peles/cubo_de_magma.receita.json','nether/peles/cubo_de_magma.receita.json')
copia('modelos/cajado.json','nether/modelos/cajado.json'); grava('assets/maismutantes/nether/animacoes/cajado.json',{})
for e in ('png','png.mcmeta'): copia(f'icones/nucleo_de_magma.{e}',f'textures/item/nucleo_de_magma.{e}')
# O cinto vestido, para a base dos acessórios (o integrador desenha)
copia('armadura/nucleo_de_magma.json','nether/armadura/nucleo_de_magma.json'); copia('armadura/nucleo_de_magma.png','textures/entity/nether/nucleo_de_magma.png')

grava('assets/maismutantes/models/item/nucleo_de_magma.json',{'parent':'minecraft:item/generated','textures':{'layer0':'maismutantes:item/nucleo_de_magma'}})
o=json.load(open(f'{P}/modelos/cajado.json')); g=o['no_inventario']; e=o['na_mao']['escala']; gr=g['rotation']
def d(r,t,s): return {'rotation':r,'translation':t,'scale':[s]*3}
# Na mão, em terceira pessoa: a origem do modelo no centro da mão e 28 graus de inclinação, como no desenho aprovado. Primeira pessoa, chão e cabeça: escolhas nossas
grava('assets/maismutantes/models/item/cajado_esqueleto_wither.json',{'parent':'minecraft:builtin/entity','gui_light':'front','textures':{'particle':'minecraft:block/bone_block_side'},'display':{
 'gui':d(gr,g['translation'],g['scale']),
 'thirdperson_righthand':d([62,180,0],[0,-2,1],e),'thirdperson_lefthand':d([62,180,0],[0,-2,1],e),
 'firstperson_righthand':d([-8,15,8],[1,2.5,-1],.62),'firstperson_lefthand':d([-8,15,8],[1,2.5,-1],.62),
 'ground':d([0,0,0],[0,3,0],.5),'fixed':d([-gr[0],gr[1]+180,gr[2]],[0,0,0],g['scale']),'head':d([0,0,0],[0,14,0],.6)}})

grava('data/curios/tags/items/belt.json',{'replace':False,'values':['maismutantes:nucleo_de_magma']})      # espaço do cinto no Curios

pt,en=(json.load(open(f'{R}/lang/{l}.json',encoding='utf8')) for l in ('pt_br','en_us'))
def t(k,p,i): pt[k]=p; en[k]=i
for k,p,i,sq in (('cubo_de_magma','Cubo de Magma Mutante','Mutant Magma Cube',[('magma_cream',5,10),('magma_block',2,6)]),('esqueleto_wither','Esqueleto Wither Mutante','Mutant Wither Skeleton',[('bone',5,10),('coal',4,9)])):
    k+='_mutante'; t(f'entity.maismutantes.{k}',p,i); t(f'item.maismutantes.{k}_spawn_egg',f'Ovo Gerador de {p}',f'{i} Spawn Egg')
    grava(f'assets/maismutantes/models/item/{k}_spawn_egg.json',{'parent':'minecraft:item/template_spawn_egg'})
    grava(f'data/maismutantes/loot_tables/entities/{k}.json',{'type':'minecraft:entity','pools':[{'rolls':1,'entries':[{'type':'minecraft:item','name':f'minecraft:{n}','functions':[{'function':'minecraft:set_count','count':{'type':'minecraft:uniform','min':a,'max':b}},{'function':'minecraft:looting_enchant','count':{'type':'minecraft:uniform','min':0,'max':2}}]}]} for n,a,b in sq]})
t('entity.maismutantes.caveira','Caveira','Skull')
t('entity.maismutantes.esqueleto_wither_mutante.evolui','O Esqueleto Wither está virando o Wither! Derrote-o agora ou fuja!','The Wither Skeleton is turning into the Wither! Defeat it now or run!')
t('item.maismutantes.nucleo_de_magma','Núcleo de Magma','Magma Core')
t('item.maismutantes.nucleo_de_magma.dica','Liga sozinho ao pegar fogo ou cair na lava: %s segundos sem se queimar','Turns on by itself when you catch fire or fall into lava: %s seconds without burning')
t('item.maismutantes.nucleo_de_magma.dica2','Espera: %s segundos, contados de quando liga','Cooldown: %s seconds, counted from when it turns on')
t('item.maismutantes.nucleo_de_magma.ligou','Núcleo de Magma: %s segundos sem se queimar','Magma Core: %s seconds without burning')
t('item.maismutantes.cajado_esqueleto_wither','Cajado do Esqueleto Wither','Wither Skeleton Staff')
t('item.maismutantes.cajado_esqueleto_wither.dica','Botão direito: atira uma caveira com o efeito do Wither','Right-click: shoots a skull that inflicts Wither')
t('item.maismutantes.cajado_esqueleto_wither.dica2','Não quebra blocos nem fere você. Funciona também na outra mão','Never breaks blocks or hurts you. Also works in the other hand')
t('jei.maismutantes.nucleo_de_magma','Solto pelo Cubo de Magma Mutante, morto por um jogador. Só o grande o solta; os 4 menores não soltam nada.','Dropped by the Mutant Magma Cube when killed by a player. Only the big one drops it; the 4 smaller ones drop nothing.')
t('jei.maismutantes.cajado_esqueleto_wither','Solto pelo Esqueleto Wither Mutante quando um jogador o mata, ou na hora em que ele vira o Wither. Nunca nos dois casos.','Dropped by the Mutant Wither Skeleton when a player kills it, or at the moment it turns into the Wither. Never both.')
grava('assets/maismutantes/lang/pt_br.json',pt); grava('assets/maismutantes/lang/en_us.json',en)
