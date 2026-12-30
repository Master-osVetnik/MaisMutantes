"""Ícone novo do Cajado do Esqueleto Wither (27/12/2026): 32x32, desenhado do zero, nenhum pixel do Minecraft."""
from itens27 import *
CABECA="""
kkkkkkkkkkkkk
kLlllllllmmdk
klmmdmmmmmddk
klmmmmmddmddk
klkkkmmmkkkdk
kmWWWkdkWWWdk
kmkeWWkWWekdk
kmmkkkdkkkddk
kmmddkkkddmdk
kmkkkkkkkkkdk
kmkWWkWkWWkdk
kdkkkkkkkkkdk
kkkkkkkkkkkkk
"""
CP={'k':'#0b0a0d','L':'#a29ea8','l':'#77727d','m':'#4d4952','d':'#322f37','W':'#f4fbfb','e':'#8fb9bd'}
def cajado_novo():
    f=Fig(32); OS=['#aaa6b0','#77727d','#4d4952','#322f37']
    c=np.array(bez((2.8,29.2),(8,24),(12,20),(18.5,13.5))); mk,s,v,R=tubo(c,lambda s:1.75+.75*(np.cos(s*np.pi*2*3)>.72)); f.poe(mk,OS,1.3-v*1.5,red(R,v)+.6,'#0b0a0d',.15)      # osso com nós
    c=np.array(bez((12.7,13.7),(14.4,15.5),(16.3,17.4),(18.1,19.2))); mk,s,v,R=tubo(c,lambda s:1.7-.5*(abs(s-.5)>.38)); f.poe(mk,OS,1.2-v*1.4,3.4,'#0b0a0d',.2)                    # a trave de osso, como no cajado aprovado
    for y,l in enumerate(CABECA.strip().split('\n')):
        for x,q in enumerate(l): f.px(CP[q],(17+x,2+y),g=11,esc='',luz=q in 'We')
    return f.fim()
if __name__=='__main__':
    import gerar27 as G; m=16; im=Image.new('RGB',(1500,600),G.ESC); d=ImageDraw.Draw(im); G.texto(d,(m,12),'Cajado do Esqueleto Wither: ícone refeito',30); a,b=cajado()[0],cajado_novo()[0]
    for x,t,q,cor_ in((m+8,'ANTES',a,(255,170,120)),(m+400,'DEPOIS',b,(120,230,140))): d=ImageDraw.Draw(im); G.texto(d,(x,60),t,22,cor_); G.casa(im,x+12,108,q,320)
    d=ImageDraw.Draw(im); d.rectangle((830,92,1484,436),fill=(198,198,198)); G.texto(d,(842,98),'No inventário: antes, depois, vara de Blaze, Meia-lua, Bração e Osso',15,(50,50,50),False); fila=[a,b,TX['i_blaze_rod'],machadoes27.PARES['a'][0][0],bracao()[0],osso()[0]]
    for i,q in enumerate(fila): G.casa(im,846+i*42,130,q,32); G.casa(im,850+i*106,184,q,96)
    d=ImageDraw.Draw(im); G.texto(d,(842,300),'Na mão, continua o cajado A aprovado:',15,(50,50,50),False); j=jogador(namao('cajado')); l=(250,250); im.paste(foto(j,30,cabe(j,l,(30,),m=12),l),(1230,310)); im.save(f'{AQUI}/cajado-novo.png')
