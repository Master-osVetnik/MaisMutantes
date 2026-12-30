#!/usr/bin/env python3
"""arcos-B-puxando.png (antes e depois) e arcos-B-puxando.gif. Uso: python folha_b.py, depois de icones_arcos.py."""
import sys; sys.dont_write_bytecode=True
from PIL import Image,ImageDraw,ImageFont
from icones_arcos import AQUI,ARCOS,QUADROS
NOME=('Madeira-raiz','Cobre oxidado','Ardósia e redstone','Ametista','Sculk'); L=160
FN=lambda t,b=True:ImageFont.truetype('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf',t)
ab=lambda n,q,p='B':Image.open(f'{AQUI}/{p}/arco_{n}{q}.png')
def casa(im,a,x,y,l,g=2):
    d=ImageDraw.Draw(im); d.rectangle((x-g,y-g,x+l+g-1,y+l+g-1),fill='#ffffff'); d.rectangle((x-g,y-g,x+l-1,y+l-1),fill='#373737'); d.rectangle((x,y,x+l-1,y+l-1),fill='#8b8b8b'); a=a.resize((l,l),Image.NEAREST); im.paste(a,(x,y),a)
CA,CD,CR=200,730,1260; W,H=1870,1010; im=Image.new('RGB',(W,H),'#262b33'); d=ImageDraw.Draw(im); t=lambda x,y,s,z=18,c='#ffffff',b=True:d.text((x,y),s,font=FN(z,b),fill=c)
t(16,12,'Arcos da B puxando: antes e depois',28); t(16,64,'parado (não muda)',15,'#c3cad4',False); t(CA,60,'ANTES: 0, 1 e 2',20,'#ffaa80'); t(CD,60,'DEPOIS: 0, 1 e 2',20,'#7be08d'); t(CR,40,'no tamanho real',18); t(CR,64,'ANTES',16,'#ffaa80'); t(CR+306,64,'DEPOIS',16,'#7be08d')
for i,n in enumerate(ARCOS):
    y=96+i*182; casa(im,ab(n,''),20,y,L-20); t(16,y+145,NOME[i],14)
    for k in(1,2,3): casa(im,ab(n,QUADROS[k],'B/antes'),CA+(k-1)*170,y,L); casa(im,ab(n,QUADROS[k]),CD+(k-1)*170,y,L)
    for l,yy in((64,0),(48,72),(32,128)):
        for k in range(4): casa(im,ab(n,QUADROS[k],'B/antes' if k else 'B'),CR+k*(l+6),y+yy,l); casa(im,ab(n,QUADROS[k]),CR+306+k*(l+6),y+yy,l)
im.save(AQUI+'/arcos-B-puxando.png')
fr=[]
for k in(0,1,2,3):
    g=Image.new('RGB',(5*204+12,212),'#262b33')
    for i,n in enumerate(ARCOS): casa(g,ab(n,QUADROS[k]),12+i*204,10,192)
    fr.append(g)
todos=Image.new('RGB',(fr[0].width,212*4)); [todos.paste(g,(0,212*k)) for k,g in enumerate(fr)]; pal=todos.quantize(255,dither=0); fr=[g.quantize(palette=pal,dither=0) for g in fr]
fr[0].save(AQUI+'/arcos-B-puxando.gif',save_all=True,append_images=fr[1:],duration=[700,450,350,1100],loop=0,disposal=1)
