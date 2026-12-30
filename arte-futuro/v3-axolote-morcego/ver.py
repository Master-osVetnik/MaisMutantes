import sys
from comum import *
mod=__import__(sys.argv[1]); 
if sys.argv[1]=='axolote': mod.usa('rosa')
m=pronto('x',mod.modelo(*sys.argv[3:4])); a,b=medidas(m[0]); print('caixas',conta(m[0]),'tam',(b-a)/16,m[0]['tam'])
E=float(sys.argv[4]) if len(sys.argv)>4 else 7
def f(y,p=10): return foto(m,y,E,1400,p)
salva(sys.argv[2],[([f(0),f(35)],['frente','3/4'],620),([f(90),f(205)],['lado','costas'],620),([preta(f(0)),preta(f(35))],['','' ],620)])
