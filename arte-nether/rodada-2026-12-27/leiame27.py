"""Atualiza ../pronto/LEIA.md: tabela de bichos, quadros de aviso e acerto (lidos dos próprios JSON) e itens."""
import json,os
P=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','pronto')); s=open(P+'/LEIA.md').read()
J=lambda b:json.load(open(f'{P}/animacoes/{b}.json'))
i=s.index('## Itens: ') if '## Itens: ' in s else len(s); i=min(i,s.index('## Golpes: ') if '## Golpes: ' in s else i); s=s[:i].rstrip()+'\n\n'
for a,b in (('| Hoglin, Zoglin, Blaze, Strider | mesmo nome | **não há** | Minecraft |','| Hoglin, Zoglin, Blaze | mesmo nome | golpes, ver a tabela abaixo | Minecraft |\n| Strider | `strider` | em código; os dois lugares estão em `assentos` | Minecraft |'),('| Cubo de Magma C, Punhos | `cubo_de_magma` | **não há** | receita |','| Cubo de Magma C, Punhos | `cubo_de_magma` | golpes, ver a tabela abaixo | receita |'),('| Ghast, variação 2 | `ghast` | balanco, balanco_atacando | receitas calmo e atacando |','| Ghast, variação 2 com ventosas (grau 3) | `ghast` | balanco, balanco_atacando, **abraco** | receitas calmo e atacando |'),('| Esqueleto Wither, cajado A | `esqueleto_wither` | lancando_caveira (uma pose) | Minecraft |','| Esqueleto Wither, cajado A | `esqueleto_wither` | lancando_caveira (uma pose), batida_do_cajado, terceira_cabeca | Minecraft |'),
 ('contínuos e em laço;','contínuos; `repete` diz se é laço;'),('(o Martelão usa `martelao_3d.png`)','(o Martelão usa `martelao_3d.png`; a Roda de Fogo também é uma)')): s=s.replace(a,b)
g=J('ghast')['abraco']; M=g['momentos']; ms=g['ms_por_quadro']; T=lambda q,m=60:f'{q} ({q*m/1000:.1f} s)'.replace('.',',')
t=f"""## Golpes: quadro do aviso e do acerto
Quadros contados a partir de 0; 60 ms cada (Ghast 70 ms). Também estão em `marcas` (no Ghast, `momentos`) dentro de cada JSON. Andar, flutuar, respirar e girar são feitos em código; as animações `andar`, `flutuar` e `balanco` que aparecem em alguns arquivos são só referência, pode ignorar.
Antes de um golpe, misturar 2 ou 3 quadros da pose atual com o quadro 0.

### Ghast: `abraco` (aprovado pelo usuário, versão final; substitui o agarrão antigo)
| Momento | Quadro |
|---|---|
| Aviso: abre os dois tentáculos compridos | {T(M['aviso'][0],ms)} a {T(M['aviso'][1],ms)}; dá para fugir até o {M['preso_no_quadro']-1} |
| **Preso**: as pontas se cruzam atrás dele | {T(M['preso_no_quadro'],ms)} |
| Erguido | {M['preso_no_quadro']} a {M['no_abraco_no_quadro']-1} |
| **Apertos** (dano) | {', '.join(T(q,ms) for q in M['apertos_nos_quadros'])} |
| **Solto**, jogado para o alto | {T(M['solto_no_quadro'],ms)} |
| De volta ao repouso | {T(M['de_volta_ao_repouso'],ms)} |

`jogador.pes` dá, em blocos, onde ficam os pés do jogador em cada quadro. Do {M['solto_no_quadro']} em diante é só sugestão: ali vale a física do jogo. O desenho supõe o jogador {-g['jogador']['pes'][0][1]:.1f} blocos abaixo do pé da entidade e {g['jogador']['pes'][0][2]:.1f} blocos à frente do centro; o corpo parado também passa 9 blocos abaixo de y=24 (são os tentáculos), então desenhar o Ghast mais alto na mesma medida; em outra distância, puxar o jogador para esse ponto durante o fechamento. Pele: {g['pele']}. Os 4 tentáculos da frente têm agora mais juntas (gomos curtos). Escala 2,677, a mesma de antes.
""".replace('.0 blocos',' blocos')
L=[]
def lin(b,a,av,ac,n):
    j=J(b).get(a)
    if j: L.append(f"| {b} | `{a}` | {j['quadros']} | {av(j)} | {ac(j)} | {n} |")
kp=lambda j,x:next(p['quadro'] for p in j['poses_principais'] if x in p['nome']); m=lambda k:(lambda j:', '.join(map(str,j['marcas'][k])) if isinstance(j['marcas'][k],list) else str(j['marcas'][k])); r=lambda a,b:(lambda j:f'{a(j)} a {b(j)}')
lin('hoglin','investida_aviso',lambda j:f"1 a {j['quadros']-1}",lambda j:'não acerta',"raspa o casco nos quadros "+', '.join(map(str,J('hoglin')['investida_aviso']['marcas']['raspada'])))
lin('hoglin','investida_corrida',lambda j:'—',lambda j:'por contato','laço; repetir enquanto corre')
lin('hoglin','investida_arremesso',lambda j:'—',m('acerta'),'se acertou alguém; jogador sai para o alto no 3')
lin('hoglin','investida_batida',lambda j:'—',lambda j:'bate na parede no 2','se errou; emenda em `tonto`')
lin('hoglin','tonto',lambda j:'—',lambda j:'—','laço de 3 segundos exatos, 3 voltas da cabeça')
z=J('zoglin')
lin('zoglin','ataque',lambda j:f"1 a {j['marcas']['acerta'][0]-3}",m('acerta'),'dois rasgos com as presas')
lin('zoglin','cair',lambda j:'—',lambda j:f"toca o chão no {j['marcas']['cai_no_quadro']}",'o fogo encolhe por `escala`; segurar o último quadro cerca de 1 s')
lin('zoglin','levantar',lambda j:'0 a 12, treme e reacende',lambda j:f"ruge no {j['marcas']['rugido']}",'volta a atacar no fim')
lin('blaze','soco',lambda j:f"1 a {j['marcas']['acerta'][0]-3}",m('acerta'),'direita e depois esquerda; a roda acelera no aviso')
lin('blaze','solta_anel',lambda j:f"1 a {j['marcas']['solta_o_anel']-3}",lambda j:f"anel sai no {j['marcas']['solta_o_anel']}",'o anel é projétil; nasce no centro da roda')
lin('blaze','cair_sem_chamas',lambda j:f"0 a {j['marcas']['cai_no_quadro']-1}",lambda j:f"toca o chão no {j['marcas']['cai_no_quadro']}",'segurar o último quadro enquanto estiver fraco; tocar ao contrário para voltar')
lin('cubo_de_magma','pulo',lambda j:f"1 a {j['marcas']['sai_do_chao']-1}",lambda j:f"esmaga no {j['marcas']['bate_no_chao']}",'preparar, pular e esmagar; altura e avanço em `deslocamento_em_blocos`, para mover a entidade')
lin('cubo_de_magma','soco_no_chao',lambda j:f"1 a {j['marcas']['onda_no_quadro']-3}",m('onda_no_quadro'),'a onda nasce aí e corre 1 bloco a cada 2 quadros')
lin('cubo_de_magma','divisao',lambda j:'treme e incha',lambda j:f"troca pelos 4 no {j['marcas']['troca_pelos_quatro_no_quadro']}",'os menores: mesmo modelo, metade da escala')
lin('cubo_de_magma','nascer',lambda j:'—',m('pousa'),'para cada um dos 4')
lin('esqueleto_wither','batida_do_cajado',lambda j:f"1 a {j['marcas']['acerta']-3}",m('acerta'),'')
lin('esqueleto_wither','terceira_cabeca',lambda j:f"0 a {j['marcas']['nasce_no_quadro']-1}",lambda j:f"nasce no {j['marcas']['nasce_no_quadro']}",f"vira o Wither Boss no {J('esqueleto_wither')['terceira_cabeca']['marcas']['vira_wither_no_quadro']}") if 'terceira_cabeca' in J('esqueleto_wither') else None
t+="\n### Os outros\n| Bicho | Animação | Quadros | Aviso | Acerto | Observação |\n|---|---|---|---|---|---|\n"+'\n'.join(L)+"""

- **`escala` por quadro:** um número, ou três (`xScale, yScale, zScale`), como no `ModelPart`. Serve para esmagar e esticar o Cubo e para apagar o fogo.
- **Esqueleto Wither:** a parte `c/c3` é a terceira cabeça, escondida dentro do peito (`escondida`): não desenhar fora de `terceira_cabeca`.
- **Blaze:** as 8 chamas da roda são `c/sol/fs0` a `c/sol/fs7`; esconder uma para cada bola de neve. O modelo passa 9 pixels abaixo de y=24: desenhar 0,6 bloco mais alto, menos em `cair_sem_chamas`, que já termina encostado em y=24 (levar essa altura a zero durante a queda).
"""
a=json.load(open(P+'/modelos/strider.json')).get('assentos')
if a: t+='- **Strider, dois lugares nas costas** (quadril do jogador, em blocos a partir do pé da entidade): '+'; '.join(f"{q['nome']}: altura {q['altura']}, {'frente' if q['frente']>0 else 'trás'} {abs(q['frente'])}, {abs(q['x'])} para a direita dele".replace('.',',') for q in a['em_blocos'])+'. Com sela, esconder as plantinhas `'+'`, `'.join(a['esconder_com_sela'])+'`.\n'
t+="""
## Itens: finais e o que não usar (27/12/2026)
`armadura/` traz as peças em relevo, para vestir. Cada JSON diz em `preso_a` a que parte do jogador prender, com a origem no pivô dessa parte.

| Item | Vestido ou na mão | Ícone |
|---|---|---|
| Manopla Podre, **opção C** (braçadeira) | `armadura/manopla_podre.json`, braço direito | `icones/manopla_podre.png` |
| Elmo de Presas, opção A | `armadura/elmo_de_presas.json`, cabeça; camada comum `hoglin_layer_1.png` | `icones/elmo_de_presas.png` |
| Osso Furioso, colar | `armadura/colar_osso_furioso.json`, corpo | `icones/osso_furioso.png` (novo, no cordão) |
| Roda de Fogo | `armadura/roda_fechada.json` e `roda_aberta.json`, corpo; figura em `armas/roda_de_fogo.*` | `icones/roda_de_fogo.png` |
| Núcleo de Magma, cinto | `armadura/nucleo_de_magma.json`, corpo | `icones/nucleo_de_magma.png` |
| Botas de Strider | `armadura/botas_3d.json`, pernas (corrigidas: afastadas uma da outra) | `icones/botas_de_strider.png` |
| Cajado, opção C | `modelos/cajado.json`; no inventário aparece o próprio modelo (`no_inventario`, com desenhista de item próprio) | sem PNG |
| Tentáculo de Ghast, opção B | `armas/tentaculo_de_ghast.json` | `icones/tentaculo_de_ghast.png` |

- **Não usar:** `icones/bracao_podre.png` e `icones/presa_de_hoglin.png` (provisórios antigos). A Manopla D, mostrada na prancha, não foi escolhida nem exportada.
- **Roda de Fogo:** para girar, rodar a parte da roda no próprio eixo x. Aberta, fica 12,6 pixels atrás do centro do corpo: nem o braço nem as armas do Nether encostam nela na corrida.
"""
open(P+'/LEIA.md','w').write(s+t)
