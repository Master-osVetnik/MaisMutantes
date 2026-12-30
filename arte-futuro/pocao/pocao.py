#!/usr/bin/env python3
"""Coração do Warden e Mutagênico: 3 opções de cada. Uso: pocao.py <pasta com texturas soltas do jogo> <pasta com as do Mutant Monsters>
Tudo que é nosso é desenhado aqui. O vidro, o Elemento X e os itens de comparação só são lidos para a prancha; o vidro não é gravado:
os arquivos do Mutagênico trazem só o líquido, que no jogo vai por baixo do vidro do próprio Minecraft."""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)); MC, MM = sys.argv[1:3]
h = lambda s, a=255: tuple(int(s[i:i + 2], 16) for i in (1, 3, 5)) + (a,)
PAL = dict(k='#04161c', d='#0a2b35', t='#0f4a56', u='#17707a', n='#87937c', b='#c9cda0', B='#eef0cf')
BRI = [dict(v='#0f4a56', c='#17707a', C='#1fa3a6', W='#56d8d4'), dict(v='#12626c', c='#1ca0a4', C='#33d6d3', W='#a5fbf0'), dict(v='#17808a', c='#2ad0cf', C='#7dfaf0', W='#f0fff8')]
COR = {'A': ('Costelas por fora', '''
................
...kkkk..kkkk...
..kuuttkkttddk..
.kuBtddvvdddbdk.
.kutBbdvvdbbddk.
.kttdddcCvdddtk.
.kBttvcCWCvdbbk.
.kdBbdcWCcdbbdk.
..kddbdcCcbddk..
..kBtddvcvddbk..
...kbbdvvdbbk...
...kkddddddkk...
....kkbddbkk....
.....kkbbkk.....
......kkkk......
................'''), 'B': ('Coração vivo', '''
......kkk.......
.....kBBbk......
.....kuddk.kkk..
..kkkkutdkkBbk..
.kuuutkutdkutk..
.kuttttduudutk..
kuttddddttddddk.
kutddcCcdddvddk.
kutdcCWCcdvcddk.
kttdvcCCcvcvddk.
.kttddccvcvdddk.
.ktttddvcdddtk..
..kttdddvddtk...
...kkttdddkk....
.....kkkkk......
................'''), 'C': ('Luz entre as costelas', '''
................
...kkkk..kkkk...
..kBBbbkkbbbnk..
.kBbkkkddkkkbnk.
.kbkvcvddvcvknk.
.kkdcCCccCCcdkk.
.kBkcCWCCCCckbk.
.kbbkcCWCCckbnk.
..kkkvcCCcvkkk..
..kBbkvcCvkbnk..
...kbbkvvkbnk...
...kkkddddkkk...
....kbbkkbnk....
.....kbbbnk.....
......kkkk......
................''')}
def coracao(op, n):
    im = Image.new('RGBA', (16, 16)); L = COR[op][1].strip('\n').split('\n'); assert len(L) == 16 and all(len(l) == 16 for l in L), [(i, len(l)) for i, l in enumerate(L)]
    for y, l in enumerate(L):
        for x, c in enumerate(l):
            if c != '.': im.putpixel((x, y), h({**PAL, **BRI[n]}[c]))
    return im
BATIDA = [(0, 14), (1, 2), (2, 4), (1, 3), (2, 3), (1, 5)]                        # tum-tum lento, em vigésimos de segundo
# ---- líquido: só os pixels de dentro do vidro, iguais nas três garrafas
DENTRO = {(x, y) for y, xs in {8: range(6, 11), 9: range(5, 12), 10: range(5, 12), 11: range(5, 12), 12: range(5, 12), 13: range(6, 11)}.items() for x in xs}
GARG = dict(beber=[(8, 7), (8, 6), (8, 5)], arremessar=[(8, 7), (9, 6), (9, 5)], prolongada=[(8, 7)])
V = {k: h(c) for k, c in dict(p='#07463a', e='#0c7048', m='#16a558', l='#37dd6a', L='#8dfc8e', W='#e6ffd8', c='#22c9c4', C='#8dfff2', s='#08262f', t='#0f4a56').items()}
LIQ = {'A': 'Fervura', 'B': 'Núcleo aceso', 'C': 'Borra do coração'}; N = 8
def liquido(op, forma, f):
    im = Image.new('RGBA', (16, 16)); px = {}
    for x, y in DENTRO:
        if op == 'A': c = 'L' if y == 8 else 'e' if x == 11 or y == 13 else 'm' if x >= 10 or y == 12 or x == 5 else 'l'
        elif op == 'B':
            q = ((x - 8.5) ** 2 + (y - 11) ** 2) ** .5; r = (0, 0, 1, 1, 2, 1, 1, 0)[f]; c = ('W' if r == 2 else 'C') if q < 1 else ('C' if r == 2 else 'c') if q < 1.3 else 'L' if q < 1.3 + r * .45 else 'l' if q < 2.4 else 'm' if q < 3.1 else 'e'
            if y == 8: c = 'l' if x < 10 else 'm'
        else:
            onda = ((x + f // 2) % 4 == 0); c = 'L' if y == 8 else 'l' if y == 9 else ('l' if x < 8 else 'm') if y == 10 else ('t' if onda else 'e') if y == 11 else 's' if not onda else 't'
        px[x, y] = c
    if op == 'C': px[7 if f < 4 else 8, 12] = 'C' if f % 4 == 1 else 'c'; px[9, 13 if f < 4 else 12] = 'c'; px[5, 12] = 'c' if f >= 4 else 't'
    g = GARG[forma]
    traj = {'A': [([(7, 12), (7, 11), (7, 10), (8, 9), (8, 8)] + g, 0, 'WL'), ([(9, 13), (9, 12), (9, 11), (9, 10), (9, 9), (10, 8)], 2, 'WL'), ([(5, 12), (5, 11), (5, 10), (5, 9)], 5, 'CC')],
            'B': [([(9, 9), (9, 8)] + g, 2, 'WL'), ([(5, 12), (5, 11), (5, 10), (5, 9), (6, 8)], 5, 'WL')], 'C': [([(8, 11), (8, 10), (8, 9), (8, 8)] + g, 0, 'CC'), ([(5, 11), (5, 10), (5, 9), (6, 8)], 3, 'WW'), ([(11, 11), (11, 10), (11, 9), (10, 8)], 6, 'WW')]}[op]
    for cam, ini, cc in traj:
        i = (f - ini) % N
        if i < len(cam): px[cam[i]] = cc[0]
    for p, c in px.items(): im.putpixel(p, V[c])
    return im
mc = lambda n: Image.open(f'{MC}/{n}.png').convert('RGBA').crop((0, 0, 16, 16)); mm = lambda n: Image.open(f'{MM}/{n}.png').convert('RGBA')
VID = dict(beber='potion', arremessar='splash_potion', prolongada='lingering_potion')
def frasco(op, forma, f): im = liquido(op, forma, f); im.alpha_composite(mc(VID[forma])); return im
def comum(cor, forma='beber'):
    o = mc('potion_overlay'); c = h(cor); r = Image.new('RGBA', (16, 16))
    for x in range(16):
        for y in range(16):
            p = o.getpixel((x, y)); r.putpixel((x, y), tuple(p[i] * c[i] // 255 for i in range(3)) + (p[3],))
    r.alpha_composite(mc(VID[forma])); return r
F = lambda t, b='': ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf', t); TX = (32, 32, 32, 255)
def casa(g, im, x, y, e, fundo=(139, 139, 139, 255)):
    d = ImageDraw.Draw(g); w = 16 * e; d.rectangle((x - e, y - e, x + w + e - 1, y + w + e - 1), fill=(255, 255, 255, 255)); d.rectangle((x - e, y - e, x + w - 1, y + w - 1), fill=(55, 55, 55, 255)); d.rectangle((x, y, x + w - 1, y + w - 1), fill=fundo); g.alpha_composite(im.resize((w, w), 0), (x, y))
def cinza(im): a = im.getchannel('A'); r = im.convert('L').convert('RGBA'); r.putalpha(a); return r
def prancha(f=2, ilum=2):
    g = Image.new('RGBA', (1500, 1330), (198, 198, 198, 255)); d = ImageDraw.Draw(g); d.text((30, 18), 'Coração do Warden', font=F(30, '-Bold'), fill=TX)
    for i, op in enumerate(COR):
        x = 40 + i * 490; im = coracao(op, ilum); d.text((x, 66), f'{op}. {COR[op][0]}', font=F(21, '-Bold'), fill=TX); casa(g, im, x, 104, 14); casa(g, coracao(op, 0), x + 246, 104, 4); casa(g, cinza(im), x + 246, 186, 4); casa(g, im, x + 246, 270, 2); casa(g, im, x + 292, 270, 1); d.text((x + 322, 122), 'em repouso', font=F(14), fill=TX); d.text((x + 322, 206), 'em cinza', font=F(14), fill=TX); d.text((x + 322, 276), 'no jogo', font=F(14), fill=TX)
    y = 370; d.text((40, y - 14), 'Ao lado dos itens do Minecraft e dos nossos', font=F(17), fill=TX); ours = os.path.join(AQ, '../../src/main/resources/assets/maismutantes/textures/item/')
    fila = [coracao(o, 1) for o in COR] + [mc(n) for n in ('echo_shard', 'heart_of_the_sea', 'ghast_tear', 'nether_star', 'spider_eye', 'sculk')] + [Image.open(ours + n + '.png').convert('RGBA') for n in ('casco_mutante', 'glandula_teia', 'sino_allay', 'tentaculo_mutante')]
    for i, im in enumerate(fila): casa(g, im, 44 + i * 82, y + 16, 4)
    d.line((0, 480, 1500, 480), fill=(120, 120, 120, 255), width=3); d.text((30, 498), 'Mutagênico', font=F(30, '-Bold'), fill=TX)
    for i, op in enumerate(LIQ):
        x = 40 + i * 490; d.text((x, 546), f'{op}. {LIQ[op]}', font=F(21, '-Bold'), fill=TX); casa(g, frasco(op, 'beber', f), x, 584, 14); d.text((x, 822), 'de beber', font=F(15), fill=TX)
        for j, fo in enumerate(('arremessar', 'prolongada')): casa(g, frasco(op, fo, f), x + 250, 584 + j * 118, 6); d.text((x + 360, 620 + j * 118), ('arremessável', 'prolongada')[j], font=F(14), fill=TX)
        for j, fo in enumerate(VID): casa(g, frasco(op, fo, f), x + 90 + j * 40, 822, 2); casa(g, cinza(frasco(op, fo, f)), x + 250 + j * 40, 822, 2)
    y = 910; d.text((40, y - 24), 'Ao lado das poções do Minecraft e do Elemento X (Mutant Monsters)', font=F(17), fill=TX)
    fila = [('nosso A', frasco('A', 'beber', f)), ('nosso B', frasco('B', 'beber', f)), ('nosso C', frasco('C', 'beber', f)), ('Veneno', comum('#87a363')), ('Salto', comum('#fdff84')), ('Sorte', comum('#59c106')), ('Regeneração', comum('#cd5cab')), ('Visão noturna', comum('#c2ff66')), ('Água', comum('#385dc6')), ('Experiência', mc('experience_bottle')), ('Elemento X', mm('chemical_x'))]
    for i, (n, im) in enumerate(fila): x = 44 + i * 132; casa(g, im, x, y + 10, 6); d.text((x, y + 116), n, font=F(14), fill=TX)
    y = 1080; d.text((40, y - 18), 'Arremessáveis juntas, no escuro e em tamanho de jogo', font=F(17), fill=TX); ImageDraw.Draw(g).rectangle((30, y + 10, 1470, y + 230), fill=(24, 26, 30, 255))
    fila = [frasco(o, 'arremessar', f) for o in 'ABC'] + [comum(c, 'arremessar') for c in ('#87a363', '#fdff84', '#59c106')] + [mm('splash_chemical_x')] + [coracao(o, 1) for o in COR]
    for i, im in enumerate(fila): g.alpha_composite(im.resize((128, 128), 0), (40 + i * 142, y + 20)); g.alpha_composite(im.resize((48, 48), 0), (80 + i * 142, y + 165))
    g.convert('RGB').save(AQ + '/estudo-pocao.png')
def gif():
    q = []; tempo = [n for n, t in BATIDA for _ in range(t)] ; tot = 64; tempo = (tempo + [0] * tot)[:tot] if False else [tempo[i % len(tempo)] for i in range(len(tempo) * 2)]
    while len(tempo) % 32: tempo.append(0)
    for i in range(0, len(tempo), 2):
        g = Image.new('RGBA', (900, 330), (198, 198, 198, 255)); d = ImageDraw.Draw(g)
        for j, o in enumerate('ABC'):
            casa(g, coracao(o, tempo[i]), 30 + j * 145, 40, 8); d.text((30 + j * 145, 12), 'Coração ' + o, font=F(15, '-Bold'), fill=TX); f = (i // 4) % N; casa(g, frasco(o, 'beber', f), 470 + j * 145, 40, 8); d.text((470 + j * 145, 12), 'Mutagênico ' + o, font=F(15, '-Bold'), fill=TX)
            for k, fo in enumerate(('arremessar', 'prolongada')): casa(g, frasco(o, fo, f), 470 + j * 145 + k * 64, 200, 3)
            casa(g, coracao(o, tempo[i]), 30 + j * 145, 200, 3)
        q.append(g.convert('RGB').quantize(200, dither=0))
    q[0].save(AQ + '/animacao.gif', save_all=True, append_images=q[1:], duration=100, loop=0)
def grava():
    for o in COR:
        t = Image.new('RGBA', (16, 48)); [t.paste(coracao(o, n), (0, 16 * n)) for n in range(3)]; t.save(f'{AQ}/coracao-{o}.png'); json.dump({'animation': {'frames': [{'index': n, 'time': k} for n, k in BATIDA]}}, open(f'{AQ}/coracao-{o}.png.mcmeta', 'w'))
        for fo in VID: t = Image.new('RGBA', (16, 16 * N)); [t.paste(liquido(o, fo, n), (0, 16 * n)) for n in range(N)]; t.save(f'{AQ}/liquido-{o}-{fo}.png'); json.dump({'animation': {'frametime': 4}}, open(f'{AQ}/liquido-{o}-{fo}.png.mcmeta', 'w'))
prancha(); gif(); grava()
