#!/usr/bin/env python3
"""Leva ao mod o que já está aprovado em arte-nether/pronto/, sem mudar nada. Nada do Minecraft é copiado: só os endereços das texturas."""
import json,os,shutil
A=os.path.dirname(os.path.abspath(__file__)); P=os.path.join(A,'../arte-nether/pronto'); R=os.path.join(A,'../src/main/resources/assets/maismutantes')
MODELOS=['barbaro_meia_lua','barbaro_martelao','barbaro_duplo_gancho','piglin_facao','piglin_presa','piglin_zumbi']
ICONES=dict(meia_lua='machadao_meia_lua',martelao='martelao',duplo='machadao_duplo',gancho='machadao_gancho',facao='facao',presa='presa',manopla_podre='manopla_podre')
VESTIR=['manopla_podre','colar_osso_furioso','nucleo_de_magma']
def copia(de,para): para=os.path.join(R,para); os.makedirs(os.path.dirname(para),exist_ok=True); shutil.copyfile(os.path.join(P,de),para)
for m in MODELOS:
    o=json.load(open(f'{P}/modelos/{m}.json')); copia(f'modelos/{m}.json',f'nether/modelos/{m}.json'); copia(f'animacoes/{m}.json',f'nether/animacoes/{m}.json')
    for q in o.get('pele',{}).values(): copia('peles/'+q,('textures/entity/nether/' if q.endswith('.png') else 'nether/peles/')+q)
    for p in o['partes']:
        if 'arma' in p: t=json.load(open(f"{P}/armas/{p['arma']}.json"))['textura']; copia(f"armas/{p['arma']}.json",f"nether/armas/{p['arma']}.json"); copia('armas/'+t,'textures/entity/nether/'+t)
for v in VESTIR:
    o=json.load(open(f'{P}/armadura/{v}.json')); copia(f'armadura/{v}.json',f'nether/armadura/{v}.json'); copia('armadura/'+o['pele'],'textures/entity/nether/'+o['pele'])
for de,para in ICONES.items(): copia(f'icones/{de}.png',f'textures/item/{para}.png')
